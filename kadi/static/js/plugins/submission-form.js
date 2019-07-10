(function($) {

  $.fn.kadiSubmissionForm = function(options) {

    const settings = $.extend({
      markAsDirty: true,
      submitSelector: '#submit'
    }, options);

    return this.each(function() {
      const elem = $(this);
      if (settings.markAsDirty) {
        elem.areYouSure();
      }
      elem.submit(() => elem.find(settings.submitSelector).prop('disabled', true));
    });
  };

}(jQuery));
