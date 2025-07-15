$(document).ready(function () {
  $('.text').textillate({
    loop: true,
    sync: false, // This makes it animate one after another
    in: {
      effect: 'bounceIn',
    },
    out: {
      effect: 'bounceOut',
    }
  });
});
