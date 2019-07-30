var vm = new Vue({
  el: '#vm',
  data: {
    files: [],
    filteredFiles: [],
    page: 1,
    perPage: 10,
    prevIndex: -1,
    requestInProgress: false,
    initialized: false
  },
  methods: {
    checkFile: function(file, event) {
      const files = this.filteredFiles.slice();
      const currentIndex = files.indexOf(file);

      if (event.shiftKey && this.prevIndex >= 0) {
        const start = Math.min(currentIndex, this.prevIndex);
        const end = Math.max(currentIndex, this.prevIndex);

        for (let i = start; i <= end; i++) {
          if (i < files.length) {
            files[i].checked = event.target.checked;
          }
        }
      }
      this.prevIndex = currentIndex;
    },
    downloadFiles: function(files) {
      this.requestInProgress = true;
      $.ajax({
        url: kadi.js_resources.download_files_endpoint,
        method: 'POST',
        data: JSON.stringify(files, ['id'])
      }).done(() => {
        kadi.notifications.getNotifications(true);
      }).fail(xhr => {
        if (xhr.status === 429) {
          kadi.alerts.alert(xhr.responseJSON.description);
        } else {
          kadi.alerts.alert(xhr.responseJSON.description, {xhr: xhr, type: 'danger'});
        }
      }).always(() => this.requestInProgress = false);
    }
  },
  computed: {
    totalFilesize: function() {
      return this.filteredFiles.slice().reduce((acc, file) => acc + file.size, 0);
    },
    totalFileCounter: function() {
      return this.filteredFiles.length === 1
        ? this.filteredFiles.length + ' File'
        : this.filteredFiles.length + ' Files';
    },
    paginatedFiles: function() {
      return kadi.paginateList(this.filteredFiles, this.page, this.perPage);
    },
    checkedFiles: function() {
      return this.filteredFiles.slice().filter(file => file.checked);
    },
    allFilesChecked: {
      get: function() {
        return this.checkedFiles.length === this.filteredFiles.length;
      },
      set: function(isChecked) {
        const files = this.filteredFiles.slice();
        this.prevIndex = -1;

        if (isChecked) {
          files.forEach(file => file.checked = true);
        } else {
          files.forEach(file => file.checked = false);
        }
      }
    }
  },
  mounted: function() {
    $.ajax(kadi.js_resources.get_files_endpoint)
    .done(data => {
      data.forEach(file => file.checked = false);
      this.files = data;
      this.initialized = true;
    }).fail(xhr => kadi.alerts.alert('Error loading files.', {xhr: xhr, type: 'danger'}));
  }
});
