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
  <div>
    <label :for="id">{{ label }}</label>

    <div class="form-group mb-3">
      <div class="input-group">
        <div class="custom-file">
          <input type="file"
                 class="custom-file-input"
                 :name="name"
                 :id="id"
                 :accept="mimetypes"
                 :multiple="multiple"
                 @change="previewFile"
                 ref="files"
                 :disabled="disabled">

          <label class="custom-file-label"
                :id="id + '-label'"
                :class="{'has-error': errors.length > 0 || errorMessage}">
            {{ message }}
          </label>
        </div>

        <div v-for="error in errors" class="invalid-feedback">{{ error }}</div>
        <div v-if="errorMessage" class="invalid-feedback">{{ errorMessage }}</div>
      </div>

      <small class="form-text text-muted" v-if="errors.length === 0 && !errorMessage">{{ helpText }}</small>
    </div>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      message: 'Browse...',
      errorMessage: null
    }
  },
  props: {
    label: String,
    name: String,
    id: String,
    mimetypes: Array,
    errors: Array,
    maxSize: Number,
    type: {
      type: String,
      default: 'image'
    },
    multiple: {
      type: Boolean,
      default: false
    },
    disabled: {
      type: Boolean,
      default: false
    }
  },
  methods: {
    clearFiles: function() {
      this.message = 'Browse...';
      this.$refs.files.value = '';
    },
    previewFile: function(event) {
      let files = event.target.files;
      if (files.length > 1) {
        this.message = files.length + ' files selected';
      } else {
        this.message = files[0].name;
      }

      if (this.maxSize > 0) {
        let size = 0;
        files = Array.prototype.slice.call(files);
        files.forEach(file => {
          size += file.size;
        });

        if (size > this.maxSize) {
          this.errorMessage = 'File exceeds the maximum size.';
          this.clearFiles();
        } else {
          this.errorMessage = null;
        }
      }
    },
  },
  computed: {
    helpText: function() {
      if (this.type === 'image') {
        return `Allowed are JPEG or PNG images with a maximum size of ${kadi.utils.filesizeFormat(this.maxSize)}.`;
      }
      return '';
    }
  },
  watch: {
    disabled: function() {
      if (this.disabled) {
        this.clearFiles();
      }
    }
  }
};
</script>
