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
  <div :class="{'form-group': isField}">
    <label class="form-control-label" :for="id" v-if="isField">{{ label }}</label>

    <div v-if="isField">
      <select :class="{'has-error': errors.length > 0}"
              :id="id"
              :name="name"
              multiple
              ref="select"
              v-if="multiple">
      </select>
      <select :class="{'has-error': errors.length > 0}"
              :id="id"
              :name="name"
              ref="select"
              v-if="!multiple">
      </select>
    </div>

    <div v-if="!isField">
      <select multiple ref="select" v-if="multiple"></select>
      <select ref="select" v-if="!multiple"></select>
    </div>

    <div v-for="error in errors" class="invalid-feedback">{{ error }}</div>
    <small class="form-text text-muted" v-if="errors.length === 0">{{ description }}</small>
  </div>
</template>

<script>
export default {
  props: {
    endpoint: String,
    multiple: Boolean,
    isField: {
      type: Boolean,
      default: false
    },
    id: {
      type: String,
      default: ''
    },
    label: {
      type: String,
      default: ''
    },
    name: {
      type: String,
      default: ''
    },
    errors: {
      type: Array,
      default: () => []
    },
    description: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: 'Search'
    },
    noResults: {
      type: String,
      default: 'No results found'
    },
    params: {
      type: Object,
      default: () => {}
    },
    initial: {
      type: Array,
      default: () => [],
    }
  },
  mounted: function() {
    const select = $(this.$refs.select).select2({
      theme: 'bootstrap4',
      placeholder: this.placeholder,
      templateResult: data => {
        if (!data.id || !data.body) {
          return data.text;
        }
        return $(data.body);
      },
      language: {
        noResults: params => this.noResults
      },
      ajax: {
        url: this.endpoint,
        delay: 100,
        data: params => {
          return $.extend({
            page: params.page || 1,
            term: params.term
          }, this.params);
        }
      }
    });

    this.initial.forEach(option => {
      select.append(new Option(option.text, option.value, true, true)).trigger('change');
    });

    select.on('select2:select', event => this.$emit('select', event.params.data));
  }
};
</script>
