Vue.component('file-dropzone', {
  props: {
    uploadUrl: String,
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
      retryChunksLimit: 10,
      headers: {
        'X-CSRF-TOKEN': vm.csrfToken,
        'Accept': 'application/json'
      },
      init: function() {
        this.on('addedfile', file => vm.$emit('added-file', file));
        this.on('uploadprogress', (file, progress) => vm.$emit('upload-progress', file, progress));
        this.on('error', file => vm.$emit('error', file));
      },
      params: function(files, xhr, chunk) {
        return {
          id: chunk.file.upload.uuid,
          filename: chunk.file.name,
          filesize: chunk.file.size,
          chunkindex: chunk.index,
          chunkcount: chunk.file.upload.totalChunkCount
        };
      },
      chunksUploaded: function(file, done) {
        vm.$emit('chunks-uploaded', file, done);
      }
    };
  },
  template: `
    <form :action="uploadUrl" :id="id" :class="{ 'dirty': isDirty }" class="dropzone dz-clickable" >
      <div class="dz-message" data-dz-message>Drop files here or click to upload.</div>
    </form>
  `
});
