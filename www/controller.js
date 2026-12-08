$(document).ready(function () {

    function setBodyState(state, label) {
        if (state) {
            $("body").attr("data-state", state);
        }
        if (label) {
            $("#AppStateLabel").text(label);
        }
        if (window.updateSiriWaveState) {
            window.updateSiriWaveState(state);
        }
    }

    eel.expose(setAppState);
    function setAppState(state, label) {
        setBodyState(state, label);
    }

    // Display Speak / Status Message in both Start HUD and SiriWave View
    eel.expose(DisplayMessage);
    function DisplayMessage(message) {
        var text = (message || "").toString();
        $("#WishMessage").text(text);
        $("#SiriStatusText").text(text);

        var lower = text.trim().toLowerCase();
        if (lower === "listening...") {
            setBodyState("listening", "Listening");
            $("#MicBtn").addClass("mic-active");
        } else if (lower === "recognizing...") {
            setBodyState("processing", "Recognizing");
            $("#MicBtn").removeClass("mic-active");
        } else if (text.trim() !== "") {
            setBodyState("speaking", "Responding");
            $("#MicBtn").removeClass("mic-active");
        }
    }

    // Return from SiriWave back to Orb
    eel.expose(ShowHood);
    function ShowHood() {
        $("#Oval").attr("hidden", false);
        $("#SiriWave").attr("hidden", true);
        $("#MicBtn").removeClass("mic-active");
        setBodyState("ready", "Online");
    }

    // Display Chat Canvas
    eel.expose(senderText);
    function senderText(message) {
        var chatBox = document.getElementById("chat-canvas-body");
        if (message && message.trim() !== "") {
            var row = document.createElement("div");
            row.className = "row justify-content-end mb-3";
            var wrap = document.createElement("div");
            wrap.className = "width-size";
            var bubble = document.createElement("div");
            bubble.className = "sender_message";
            bubble.textContent = message;
            wrap.appendChild(bubble);
            row.appendChild(wrap);
            chatBox.appendChild(row);
            chatBox.scrollTop = chatBox.scrollHeight;
        }
    }

    eel.expose(receiverText);
    function receiverText(message) {
        var chatBox = document.getElementById("chat-canvas-body");
        if (message && message.trim() !== "") {
            var row = document.createElement("div");
            row.className = "row justify-content-start mb-3";
            var wrap = document.createElement("div");
            wrap.className = "width-size";
            var bubble = document.createElement("div");
            bubble.className = "receiver_message";
            bubble.textContent = message;
            wrap.appendChild(bubble);
            row.appendChild(wrap);
            chatBox.appendChild(row);
            chatBox.scrollTop = chatBox.scrollHeight;
        }
    }

    // Live Face Authentication Frame Stream & Badge
    eel.expose(updateFaceFrame);
    function updateFaceFrame(dataUrl, label, confidencePct, status) {
        var $img = $("#FaceCamFeed");
        var $placeholder = $("#FaceCamPlaceholder");
        var $ring = $("#FaceScannerRing");
        var $badge = $("#FaceAuthBadge");

        if (dataUrl) {
            $img.attr("src", dataUrl).attr("hidden", false);
            $placeholder.attr("hidden", true);
        } else {
            $img.attr("hidden", true);
            $placeholder.attr("hidden", false);
        }

        $ring.removeClass("scanning matched verified unknown error").addClass(status || "scanning");
        $badge.removeClass("scanning matched verified unknown error").addClass(status || "scanning");

        if (status === "verified" || status === "matched") {
            $badge.html(`<i class="bi bi-person-check-fill me-1"></i> ${label} (${confidencePct}% match)`);
            $("#VerifiedUserLabel").text(`Verified: ${label}`);
            $("#FaceAuthActions").attr("hidden", true);
        } else if (status === "unknown") {
            $badge.html(`<i class="bi bi-person-exclamation me-1"></i> Unknown face (${confidencePct}%)`);
        } else if (status === "error") {
            $badge.html(`<i class="bi bi-camera-video-off me-1"></i> ${label}`);
            $("#FaceAuthActions").attr("hidden", false);
        } else {
            $badge.html(`<i class="bi bi-upc-scan me-1"></i> ${label}`);
        }
    }

    eel.expose(showFaceAuthFailed);
    function showFaceAuthFailed() {
        $("#FaceAuthActions").attr("hidden", false);
        $("#FaceScannerRing").removeClass("scanning matched verified").addClass("error");
        $("#FaceAuthBadge")
            .removeClass("scanning matched verified")
            .addClass("error")
            .html('<i class="bi bi-x-circle me-1"></i> Face not recognized. Click Retry.');
    }

    // Face auth stage transitions
    eel.expose(hideLoader);
    function hideLoader() {
        $("#Loader").attr("hidden", true);
        $("#FaceAuth").attr("hidden", false);
        $("#FaceAuthActions").attr("hidden", true);
    }

    eel.expose(hideFaceAuth);
    function hideFaceAuth() {
        $("#FaceAuth").attr("hidden", true);
        $("#FaceAuthSuccess").attr("hidden", false);
    }

    eel.expose(hideFaceAuthSuccess);
    function hideFaceAuthSuccess() {
        $("#FaceAuthSuccess").attr("hidden", true);
        $("#HelloGreet").attr("hidden", false);
    }

    eel.expose(hideStart);
    function hideStart() {
        $("#Start").attr("hidden", true);
        $("#Oval").addClass("animate__animated animate__zoomIn").attr("hidden", false);
        setBodyState("ready", "Online");
    }
});
