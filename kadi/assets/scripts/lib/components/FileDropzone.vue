<!-- Copyright 2020 Karlsruhe Institute of Technology
   -
   - Licensed under the Apache License, Version 2.0 (the "License");
   - you may not use this file except in compliance with the License.
   - You may obtain a copy of the License at
   -
   -     http://www.apache.org/licenses/LICENSE-2.0
   -
   - Unless required by applicable law or agreed to in writing, software
   - distributed under the License is distributed on an "AS IS" BASIS,
   - WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   - See the License for the specific language governing permissions and
   - limitations under the License. -->

<template>
  <form :id="id" class="dropzone dz-clickable">
    <div class="dz-message" data-dz-message>{{ i18n.t('dropzone') }}</div>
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
      default: 'dropzone',
    },
  },
  mounted() {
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
        'Accept': 'application/json',
      },
      init() {
        this.on('addedfile', (file) => vm.$emit('added-file', file));
        this.on('error', (file, response, xhr) => vm.$emit('error', file, response, xhr));
        this.on('uploadprogress', (file, progress) => vm.$emit('upload-progress', file, progress));
      },
      chunksUploaded(file, done) {
        vm.$emit('chunks-uploaded', file, done);
      },
      /* eslint-disable consistent-return */
      params(files, xhr, chunk) {
        if (chunk) {
          return {
            index: chunk.index,
            size: chunk.dataBlock.data.size,
          };
        }
      },
      /* eslint-enable consistent-return */
    };
  },
};
</script>
