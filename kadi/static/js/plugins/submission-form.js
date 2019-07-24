(function($) {

  $.fn.kadiSubmissionForm = function(submitSelector='#submit') {
    return this.each(function() {
      const elem = $(this);
      elem.submit(() => elem.find(submitSelector).prop('disabled', true));
    });
  };

}(jQuery));
