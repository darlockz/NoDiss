import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation {
    id: presentation
    Slide {
        Image {
            source: "slide1.png"
            width: 800; height: 480
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
    }
}
