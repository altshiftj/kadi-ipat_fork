<template>
  <form :id="id" class="dropzone dz-clickable">
    <div class="dz-message" data-dz-message>Drop files here or click to upload.</div>
  </form>
</template>

<style lang="scss" scoped>
@import '~dropzone/dist/dropzone';

.dropzone {
  border: 2px dashed #b5bbc2;
  border-radius: 5px;
  height: 75px;
  min-height: 0px;
  text-align: center;

  .dz-message {
    text-align: center;
    color: #b5bbc2;
    position: relative;
    bottom: 25px;
  }
}
</style>

<script>
import Dropzone from 'dropzone';

export default {
  props: {
    getUploadUrl: Function,
    csrfToken: String,
    chunkSize: Number,
    id: {
      type: String,
      default: 'dropzone'
    }
  },
  mounted: function() {
    const vm = this;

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
  }
};
</script>
