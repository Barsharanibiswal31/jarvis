$(document).ready(function () {

    // Theme Palette Definitions
    const THEMES = {
        cyan:    { accent: "#00d4ff", secondary: "#2563eb", rgb: [0, 212, 255],   rgb2: [37, 99, 235] },
        cobalt:  { accent: "#4f46e5", secondary: "#06b6d4", rgb: [79, 70, 229],   rgb2: [6, 182, 212] },
        emerald: { accent: "#10b981", secondary: "#06b6d4", rgb: [16, 185, 129],  rgb2: [6, 182, 212] },
        violet:  { accent: "#a855f7", secondary: "#ec4899", rgb: [168, 85, 247],  rgb2: [236, 72, 153] },
        amber:   { accent: "#f59e0b", secondary: "#ef4444", rgb: [245, 158, 11],  rgb2: [239, 68, 68] },
        crimson: { accent: "#f43f5e", secondary: "#fb923c", rgb: [244, 63, 94],   rgb2: [251, 146, 60] }
    };

    function hexToRgb(hex) {
        const clean = hex.replace("#", "");
        const num = parseInt(clean, 16);
        return [(num >> 16) & 255, (num >> 8) & 255, num & 255];
    }

    var siriWave = null;

    function applyThemeValues(accent, secondary, rgb, rgb2) {
        const root = document.documentElement;
        root.style.setProperty("--accent", accent);
        root.style.setProperty("--accent-secondary", secondary);
        root.style.setProperty("--accent-rgb", rgb.join(", "));
        root.style.setProperty("--accent2-rgb", rgb2.join(", "));

        window.jarvisThemeRGB = rgb;
        if (window.setSphereColor) {
            window.setSphereColor(rgb[0], rgb[1], rgb[2]);
        }
        if (siriWave && siriWave.set) {
            try {
                // SiriWave ios9 curveDefinition cannot always be hot-swapped; rebuild cleanly if needed
                rebuildSiriWave(accent);
            } catch (e) {}
        }
    }

    function applyNamedTheme(name) {
        const t = THEMES[name] || THEMES.cyan;
        $(".theme-swatch").removeClass("active");
        $(`.theme-swatch[data-theme="${name}"]`).addClass("active");
        $("#CustomThemePicker").val(t.accent);
        localStorage.setItem("jarvis_theme", JSON.stringify({ mode: "preset", name: name }));
        applyThemeValues(t.accent, t.secondary, t.rgb, t.rgb2);
    }

    function applyCustomTheme(hex) {
        const rgb = hexToRgb(hex);
        const rgb2 = [
            Math.max(0, Math.round(rgb[0] * 0.65)),
            Math.max(0, Math.round(rgb[1] * 0.65)),
            Math.min(255, Math.round(rgb[2] * 0.9 + 40))
        ];
        $(".theme-swatch").removeClass("active");
        localStorage.setItem("jarvis_theme", JSON.stringify({ mode: "custom", hex: hex }));
        applyThemeValues(hex, `rgb(${rgb2.join(",")})`, rgb, rgb2);
    }

    function rebuildSiriWave(accentColor) {
        const container = document.getElementById("siri-container");
        if (!container) return;
        container.innerHTML = "";
        siriWave = new SiriWave({
            container: container,
            width: Math.min(740, container.parentElement ? container.parentElement.clientWidth - 40 : 700),
            height: 170,
            style: "ios9",
            color: accentColor || "#00d4ff",
            amplitude: 1.2,
            speed: 0.28,
            autostart: true
        });
    }

    window.updateSiriWaveState = function (state) {
        if (!siriWave) return;
        if (state === "listening") {
            siriWave.setSpeed(0.36);
            siriWave.setAmplitude(1.8);
        } else if (state === "processing") {
            siriWave.setSpeed(0.45);
            siriWave.setAmplitude(1.1);
        } else if (state === "speaking") {
            siriWave.setSpeed(0.28);
            siriWave.setAmplitude(1.5);
        } else {
            siriWave.setSpeed(0.2);
            siriWave.setAmplitude(0.8);
        }
    };

    // Restore saved theme before initializing SiriWave & Eel
    rebuildSiriWave("#00d4ff");
    try {
        const saved = JSON.parse(localStorage.getItem("jarvis_theme") || "null");
        if (saved && saved.mode === "custom" && saved.hex) {
            $("#CustomThemePicker").val(saved.hex);
            applyCustomTheme(saved.hex);
        } else if (saved && saved.name && THEMES[saved.name]) {
            applyNamedTheme(saved.name);
        } else {
            applyNamedTheme("cyan");
        }
    } catch (e) {
        applyNamedTheme("cyan");
    }

    $(".theme-swatch").click(function () {
        applyNamedTheme($(this).data("theme"));
    });

    $("#CustomThemePicker").on("input", function () {
        applyCustomTheme($(this).val());
    });

    // Kick off Python startup & Face Auth
    eel.init()();

    // Activate voice command
    function triggerVoiceCommand() {
        eel.playAssistantSound();
        $("#Oval").attr("hidden", true);
        $("#SiriWave").attr("hidden", false);
        $("body").attr("data-state", "listening");
        $("#AppStateLabel").text("Listening");
        $("#SiriStatusText").text("Listening...");
        eel.allCommands()();
    }

    $("#MicBtn").click(triggerVoiceCommand);
    $("#JarvisHood").click(triggerVoiceCommand);

    $("#RetryFaceAuthBtn").click(function () {
        $("#FaceAuthActions").attr("hidden", true);
        $("body").attr("data-state", "auth");
        $("#AppStateLabel").text("Face Auth");
        eel.retryFaceAuth()();
    });

    $("#BackToOrbBtn").click(function () {
        $("#Oval").attr("hidden", false);
        $("#SiriWave").attr("hidden", true);
        $("body").attr("data-state", "ready");
        $("#AppStateLabel").text("Online");
    });

    // Win + J hotword / shortcut
    function doc_keyUp(e) {
        if (e.key === 'j' && e.metaKey) {
            triggerVoiceCommand();
        }
    }
    document.addEventListener('keyup', doc_keyUp, false);

    // Send text command
    function PlayAssistant(message) {
        if (message && message.trim() !== "") {
            $("#Oval").attr("hidden", true);
            $("#SiriWave").attr("hidden", false);
            $("body").attr("data-state", "processing");
            $("#AppStateLabel").text("Processing");
            $("#SiriStatusText").text(message);
            eel.allCommands(message);
            $("#chatbox").val("");
            $('#MicBtn').attr("hidden", false);
            $('#SendBtn').attr("hidden", true);
        }
    }

    // Quick Action Chips
    $(".chip-btn").click(function () {
        const cmd = $(this).data("cmd");
        PlayAssistant(cmd);
    });

    function ShowHideButton(message) {
        if (message.length == 0) {
            $('#MicBtn').attr("hidden", false);
            $('#SendBtn').attr("hidden", true);
        } else {
            $('#MicBtn').attr("hidden", true);
            $('#SendBtn').attr("hidden", false);
        }
    }

    $("#chatbox").keyup(function () {
        ShowHideButton($("#chatbox").val());
    });

    $("#SendBtn").click(function () {
        PlayAssistant($("#chatbox").val());
    });

    $("#chatbox").keypress(function (e) {
        if (e.which == 13) {
            PlayAssistant($("#chatbox").val());
        }
    });

    // Settings Initialization
    eel.personalInfo()();
    eel.displaySysCommand()();
    eel.displayWebCommand()();
    eel.displayPhoneBookCommand()();

    eel.expose(getData);
    function getData(user_info) {
        let data = JSON.parse(user_info);
        let idsPersonalInfo = ['OwnerName', 'Designation', 'MobileNo', 'Email', 'City'];
        let idsInputInfo = ['InputOwnerName', 'InputDesignation', 'InputMobileNo', 'InputEmail', 'InputCity'];

        for (let i = 0; i < data.length; i++) {
            $("#" + idsPersonalInfo[i]).text(data[i]);
            $("#" + idsInputInfo[i]).val(data[i]);
        }
    }

    $("#UpdateBtn").click(function () {
        let OwnerName = $("#InputOwnerName").val();
        let Designation = $("#InputDesignation").val();
        let MobileNo = $("#InputMobileNo").val();
        let Email = $("#InputEmail").val();
        let City = $("#InputCity").val();

        if (OwnerName.length > 0 && Designation.length > 0 && MobileNo.length > 0 && Email.length > 0 && City.length > 0) {
            eel.updatePersonalInfo(OwnerName, Designation, MobileNo, Email, City);
            swal({ title: "Updated Successfully", icon: "success" });
        } else {
            const toast = new bootstrap.Toast(document.getElementById('liveToast'));
            $("#ToastMessage").text("All Fields Mandatory");
            toast.show();
        }
    });

    eel.expose(displaySysCommand);
    function displaySysCommand(array) {
        let data = JSON.parse(array);
        let placeholder = document.querySelector("#TableData");
        let out = "";
        for (let i = 0; i < data.length; i++) {
            out += `
                <tr>
                    <td class="text-light">${i + 1}</td>
                    <td class="text-light">${data[i][1]}</td>
                    <td class="text-light">${data[i][2]}</td>
                    <td class="text-light"><button id="${data[i][0]}" onClick="SysDeleteID(this.id)" class="btn btn-sm btn-glow-red">Delete</button></td>
                </tr>`;
        }
        placeholder.innerHTML = out;
    }

    $("#SysCommandAddBtn").click(function () {
        let key = $("#SysCommandKey").val();
        let value = $("#SysCommandValue").val();

        if (key.length > 0 && value.length > 0) {
            eel.addSysCommand(key, value);
            swal({ title: "Updated Successfully", icon: "success" });
            eel.displaySysCommand()();
            $("#SysCommandKey").val("");
            $("#SysCommandValue").val("");
        } else {
            const toast = new bootstrap.Toast(document.getElementById('liveToast'));
            $("#ToastMessage").text("All Fields Mandatory");
            toast.show();
        }
    });

    eel.expose(displayWebCommand);
    function displayWebCommand(array) {
        let data = JSON.parse(array);
        let placeholder = document.querySelector("#WebTableData");
        let out = "";
        for (let i = 0; i < data.length; i++) {
            out += `
                <tr>
                    <td class="text-light">${i + 1}</td>
                    <td class="text-light">${data[i][1]}</td>
                    <td class="text-light">${data[i][2]}</td>
                    <td class="text-light"><button id="${data[i][0]}" onClick="WebDeleteID(this.id)" class="btn btn-sm btn-glow-red">Delete</button></td>
                </tr>`;
        }
        placeholder.innerHTML = out;
    }

    $("#WebCommandAddBtn").click(function () {
        let key = $("#WebCommandKey").val();
        let value = $("#WebCommandValue").val();

        if (key.length > 0 && value.length > 0) {
            eel.addWebCommand(key, value);
            swal({ title: "Updated Successfully", icon: "success" });
            eel.displayWebCommand()();
            $("#WebCommandKey").val("");
            $("#WebCommandValue").val("");
        } else {
            const toast = new bootstrap.Toast(document.getElementById('liveToast'));
            $("#ToastMessage").text("All Fields Mandatory");
            toast.show();
        }
    });

    eel.expose(displayPhoneBookCommand);
    function displayPhoneBookCommand(array) {
        let data = JSON.parse(array);
        let placeholder = document.querySelector("#ContactTableData");
        let out = "";
        for (let i = 0; i < data.length; i++) {
            out += `
                <tr>
                    <td class="text-light">${i + 1}</td>
                    <td class="text-light">${data[i][1]}</td>
                    <td class="text-light">${data[i][2]}</td>
                    <td class="text-light">${data[i][3] || ""}</td>
                    <td class="text-light">${data[i][4] || ""}</td>
                    <td class="text-light"><button id="${data[i][0]}" onClick="ContactDeleteID(this.id)" class="btn btn-sm btn-glow-red">Delete</button></td>
                </tr>`;
        }
        placeholder.innerHTML = out;
    }

    $("#AddContactBtn").click(function () {
        let Name = $("#InputContactName").val();
        let MobileNo = $("#InputContactMobileNo").val();
        let Email = $("#InputContactEmail").val() || "";
        let City = $("#InputContactCity").val() || "";

        if (Name.length > 0 && MobileNo.length > 0) {
            eel.InsertContacts(Name, MobileNo, Email, City);
            swal({ title: "Updated Successfully", icon: "success" });
            $("#InputContactName").val("");
            $("#InputContactMobileNo").val("");
            $("#InputContactEmail").val("");
            $("#InputContactCity").val("");
            eel.displayPhoneBookCommand()();
        } else {
            const toast = new bootstrap.Toast(document.getElementById('liveToast'));
            $("#ToastMessage").text("Name and Mobile number Mandatory");
            toast.show();
        }
    });
});

function SysDeleteID(clicked_id) {
    eel.deleteSysCommand(clicked_id);
    eel.displaySysCommand()();
}

function WebDeleteID(clicked_id) {
    eel.deleteWebCommand(clicked_id);
    eel.displayWebCommand()();
}

function ContactDeleteID(clicked_id) {
    eel.deletePhoneBookCommand(clicked_id);
    eel.displayPhoneBookCommand()();
}
