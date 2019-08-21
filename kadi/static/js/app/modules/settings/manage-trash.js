var vm = new Vue({
  el: '#vm',
  data: {
    objects: [],
    total: 0,
    perPage: 10,
    initialized: false
  },
  methods: {
    updateData: function(data) {
      this.objects = data.items;
      this.total = data._pagination.total_items;
    },
    restoreObject: function(object) {
      kadi.confirm(`Are you sure you want to restore '${object.title}'?`, () => {
        $.ajax({
          url: object._links.restore,
          method: 'POST'
        })
        .done(() => this.$refs.pagination.updateData())
        .fail(xhr => kadi.alerts.alert('Error restoring object.', {xhr: xhr, type: 'danger'}));
      });
    }
  },
  mounted: function() {
    $.ajax({
      url: kadi.js_resources.get_deleted_objects_endpoint,
      data: {per_page: this.perPage}
    })
    .done(data => {
      this.objects = data.items;
      this.total = data._pagination.total_items;
      this.initialized = true;
    })
    .fail(xhr => kadi.alerts.alert('Error loading deleted objects.', {xhr: xhr, type: 'danger'}));
  }
});
