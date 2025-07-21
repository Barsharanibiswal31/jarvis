
  $(document).ready(function () {
    $('.text').textillate({
      loop: true,
      sync: true,
      in: {
        effect: 'bounceIn',
      },
      out: {
        effect: 'bounceOut',
      },
    });
    //siri configuration

    var siriWave = new SiriWave({
    container: document.getElementById("siri-container"),
    width: 800,
    height: 200,
    style:"ios9",
    amplitude:"1",
    speed:"0.30",
    autostart:true 
        });
       //siri mesage animation
      $('.siri-message').textillate({
      loop: true,
      in: {
        effect: 'bounceIn',
      },
      out: {
        effect: 'bounceOut',
      },
    });
      //mic button click event

      $("#MicBtn").click(function () { 
          //call sound function
         console.log("🎤 Mic button clicked");
         eel.playAssistantSound()
         $("#Oval").attr("hidden", true);
         $("#SiriWave").attr("hidden", false);
        
      });
  });
