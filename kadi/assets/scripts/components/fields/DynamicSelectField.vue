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
    <base-field :field="field" v-if="field !== null">
      <template>
        <select :id="field.id"
                :name="field.name"
                :class="{'has-error': field.errors.length > 0}"
                :multiple="multiple"
                ref="select">
        </select>
      </template>
    </base-field>

    <div v-if="field === null">
      <select :multiple="multiple" ref="select"></select>
    </div>
  </div>
</template>

<script>
export default {
  props: {
    endpoint: String,
    multiple: {
      type: Boolean,
      default: false
    },
    field: {
      type: Object,
      default: null
    },
    placeholder: {
      type: String,
      default: 'Search'
    },
    requestParams: {
      type: Object,
      default: () => {}
    },
    initialValues: {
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
      ajax: {
        url: this.endpoint,
        delay: 100,
        data: params => {
          return $.extend({
            page: params.page || 1,
            term: params.term
          }, this.requestParams);
        }
      }
    });

    this.initialValues.forEach(option => {
      select.append(new Option(option.text, option.id, true, true)).trigger('change');
    });

    select.on('select2:select', event => this.$emit('select', event.params.data));
  }
};
</script>
