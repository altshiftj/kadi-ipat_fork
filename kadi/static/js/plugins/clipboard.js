(function($) {

  $.fn.kadiClipboard = function(value) {

    return this.each(function() {
      const elem = $(this);

      elem.on('click', () => {
        const textArea = document.createElement('textarea');
        textArea.value = value;
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
      });

      elem.tooltip({ title: 'Copy to clipboard' });
    });
  };

}(jQuery));
