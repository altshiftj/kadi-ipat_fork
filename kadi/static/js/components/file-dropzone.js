Vue.component('file-dropzone', {
  props: {
    getUploadUrl: Function,
    csrfToken: String,
    chunkSize: Number,
    isDirty: Boolean,
    id: {
      type: String,
      default: 'dropzone'
    }
  },
  mounted: function() {
    const vm = this;
    $('#' + vm.id).areYouSure();

    Dropzone.options[vm.id] = {
      url: vm.getUploadUrl,
      method: 'PUT',
      paramName: 'file',
      timeout: null,
      maxFiles: null,
      maxFilesize: null,
      previewsContainer: false,
      createImagethumbnails: false,
      autoQueue: false,
      chunking: true,
      chunkSize: vm.chunkSize,
      forceChunking: true,
      retryChunks: true,
      retryChunksLimit: 5,
      headers: {
        'X-CSRF-TOKEN': vm.csrfToken,
        'Accept': 'application/json'
      },
      init: function() {
        this.on('addedfile', file => vm.$emit('added-file', file));
        this.on('error', (file, response, xhr) => vm.$emit('error', file, response, xhr));
        this.on('uploadprogress', (file, progress) => vm.$emit('upload-progress', file, progress));
      },
      chunksUploaded: function(file, done) {
        vm.$emit('chunks-uploaded', file, done);
      },
      params: function(files, xhr, chunk) {
        if (chunk) {
          return {
            index: chunk.index,
            size: chunk.dataBlock.data.size
          };
        }
      }
    };
  },
  template: `
    <form :id="id" :class="{ 'dirty': isDirty }" class="dropzone dz-clickable">
      <div class="dz-message" data-dz-message>Drop files here or click to upload.</div>
    </form>
  `
});
