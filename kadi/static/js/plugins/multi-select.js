(function($) {

  $.fn.kadiMultiSelect = function(endpoint, options) {

    const settings = $.extend({
      placeholder: 'Search',
      actions: ['read'],
      templateResultFunc: data => {
        if (!data.id) {
          return data.text;
        }
        return $(data.body);
      }
    }, options);

    this.select2({
      theme: 'bootstrap4',
      placeholder: settings.placeholder,
      templateResult: settings.templateResultFunc,
      ajax: {
        url: endpoint,
        delay: 100,
        data: params => {
          const query = {
            term: params.term,
            page: params.page || 1,
            action: settings.actions
          }
          return query;
        }
      }
    });

    return this;
  };

}(jQuery));
