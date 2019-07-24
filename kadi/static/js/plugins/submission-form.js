(function($) {

  $.fn.kadiSubmissionForm = function(options) {

    const settings = $.extend({
      areYouSure: true,
      submitSelector: '#submit'
    }, options);

    return this.each(function() {
      const elem = $(this);
      if (settings.areYouSure) {
        elem.areYouSure();
      }
      elem.submit(() => elem.find(settings.submitSelector).prop('disabled', true));
    });
  };

}(jQuery));
