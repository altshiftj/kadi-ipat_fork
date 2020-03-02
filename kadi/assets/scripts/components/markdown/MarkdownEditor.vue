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
    <div class="form-group mb-0">
      <label class="form-control-label" :for="field.id">{{ field.label }}</label>

      <textarea :id="field.id"
                :name="field.name"
                :rows="rows"
                class="form-control mono"
                :class="{'has-error': field.errors.length > 0}"
                @keydown.tab.prevent
                @keydown.tab="insertTab"
                v-model="input"
                ref="textarea">
      </textarea>

      <div v-for="error in field.errors" class="invalid-feedback">{{ error }}</div>
      <div class="d-flex justify-content-between">
        <small class="form-text text-muted">This field supports Markdown syntax.</small>
        <markdown-popover class="mt-2"></markdown-popover>
      </div>
    </div>

    <div class="mb-4">
      <collapse-item :id="field.id + '-preview'"
                     :collapsed="true"
                     @collapse-item="$('#' + $event).collapse('toggle')"
                     class="text-muted">
        Preview markdown
      </collapse-item>

      <div class="collapse mt-2" :id="field.id + '-preview'">
        <div class="card">
          <div class="card-body">
            <markdown-preview :input="input"></markdown-preview>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      input: ''
    }
  },
  props: {
    field: Object,
    rows: {
      type: Number,
      default: 5
    }
  },
  methods: {
    insertTab: function() {
      const textarea = this.$refs.textarea;
      const start = textarea.selectionStart;
      const end = textarea.selectionEnd;

      this.input = `${this.input.substring(0, start)}\t${this.input.substring(end)}`;
      // Move the cursor to the correct location.
      this.$nextTick(() => textarea.selectionEnd = start + 1);
    }
  },
  watch: {
    input: function() {
      this.$emit('input', this.input);
    }
  },
  mounted: function() {
    this.input = this.field.data;
  }
};
</script>
