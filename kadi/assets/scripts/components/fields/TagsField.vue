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
  <base-field :field="field">
    <select :id="field.id"
            :name="field.name"
            :class="{'has-error': field.errors.length > 0}"
            ref="select"
            multiple>
    </select>
  </base-field>
</template>

<script>
export default {
  props: {
    field: Object,
    endpoint: String,
    maxLength: {
      type: Number,
      default: null
    },
    placeholder: {
      type: String,
      default: 'Enter or search tags'
    }
  },
  mounted: function() {
    const select = $(this.$refs.select).select2({
      theme: 'bootstrap4',
      placeholder: this.placeholder,
      tags: true,
      maximumInputLength: this.maxLength,
      ajax: {
        url: this.endpoint,
        delay: 100,
        data: params => {
          return {
            page: params.page || 1,
            term: params.term
          };
        }
      }
    });

    this.field.data.forEach(value => {
      select.append(new Option(value, value, true, true)).trigger('change');
    });
  }
};
</script>
