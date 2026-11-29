// Persistent CPU worker. Each stdin line is a JSON request, each stdout line a reply.
#include "llama.h"
#include "json-schema-to-grammar.h"
#include <nlohmann/json.hpp>

#include <algorithm>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <vector>

using Json = nlohmann::json;

static Json generate(const Json & request, llama_context * ctx, const llama_vocab * vocab) {
    const auto prompt = request.at("prompt").get<std::string>();
    const int limit = request.at("limit");
    const int size = -llama_tokenize(vocab, prompt.data(), prompt.size(), nullptr, 0, false, true);
    if (size <= 0 || size + limit > static_cast<int>(llama_n_ctx(ctx))) {
        throw std::runtime_error("Prompt vacío o fuera del contexto");
    }
    std::vector<llama_token> tokens(size);
    if (llama_tokenize(vocab, prompt.data(), prompt.size(), tokens.data(), size, false, true) != size) {
        throw std::runtime_error("Falló la tokenización");
    }

    llama_memory_clear(llama_get_memory(ctx), true);
    for (int offset = 0; offset < size; offset += llama_n_batch(ctx)) {
        const int count = std::min(size - offset, static_cast<int>(llama_n_batch(ctx)));
        if (llama_decode(ctx, llama_batch_get_one(tokens.data() + offset, count))) {
            throw std::runtime_error("Falló la evaluación del prompt");
        }
    }

    std::unique_ptr<llama_sampler, decltype(&llama_sampler_free)> sampler(
        llama_sampler_chain_init(llama_sampler_chain_default_params()), llama_sampler_free);
    if (request.contains("schema")) {
        const auto grammar = json_schema_to_grammar(common_json::parse(request.at("schema").dump()), true);
        auto * filter = llama_sampler_init_grammar(vocab, grammar.c_str(), "root");
        if (!filter) {
            throw std::runtime_error("Gramática inválida");
        }
        llama_sampler_chain_add(sampler.get(), filter);
    }
    llama_sampler_chain_add(sampler.get(), llama_sampler_init_greedy());

    std::string answer;
    int generated = 0;
    while (generated < limit) {
        auto token = llama_sampler_sample(sampler.get(), ctx, -1);
        ++generated;
        if (llama_vocab_is_eog(vocab, token)) {
            return {{"content", answer}, {"prompt_tokens", size},
                    {"completion_tokens", generated}, {"finish_reason", "stop"}};
        }
        char piece[1024];
        const int length = llama_token_to_piece(vocab, token, piece, sizeof(piece), 0, false);
        if (length < 0) {
            throw std::runtime_error("Pieza de token demasiado larga");
        }
        answer.append(piece, length);
        if (generated < limit && llama_decode(ctx, llama_batch_get_one(&token, 1))) {
            throw std::runtime_error("Falló la generación");
        }
    }
    return {{"content", answer}, {"prompt_tokens", size},
            {"completion_tokens", generated}, {"finish_reason", "length"}};
}

int main(int argc, char ** argv) {
    if (argc != 4) {
        std::cerr << "Uso: inproc_worker modelo.gguf hilos contexto\n";
        return 2;
    }
    llama_backend_init();
    auto model_params = llama_model_default_params();
    model_params.n_gpu_layers = 0;
    std::unique_ptr<llama_model, decltype(&llama_model_free)> model(
        llama_model_load_from_file(argv[1], model_params), llama_model_free);
    if (!model) {
        return 1;
    }
    auto params = llama_context_default_params();
    params.n_ctx = std::stoi(argv[3]);
    params.n_threads = params.n_threads_batch = std::stoi(argv[2]);
    std::unique_ptr<llama_context, decltype(&llama_free)> context(
        llama_init_from_model(model.get(), params), llama_free);
    if (!context) {
        return 1;
    }

    const auto * vocab = llama_model_get_vocab(model.get());
    std::cout << "ready" << std::endl;
    for (std::string line; std::getline(std::cin, line);) {
        try {
            const auto reply = generate(Json::parse(line), context.get(), vocab);
            std::cout << reply.dump(-1, ' ', false, Json::error_handler_t::replace) << std::endl;
        } catch (const std::exception & error) {
            std::cout << Json({{"error", error.what()}}).dump() << std::endl;
        }
    }
}
