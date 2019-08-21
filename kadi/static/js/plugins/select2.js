(function($) {

  $.fn.kadiSelect2 = function(endpoint, options) {

    const settings = $.extend({
      placeholder: 'Search',
      params: {},
      templateResultFunc: data => {
        if (!data.id || !data.body) {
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
          const query = $.extend({
            term: params.term,
            page: params.page || 1
          }, settings.params);

          return query;
        }
      }
    });

    return this;
  };

}(jQuery));
