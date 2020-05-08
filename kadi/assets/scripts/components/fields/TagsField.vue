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
    <dynamic-selection :endpoint="endpoint"
                       :placeholder="placeholder"
                       :max-input-length="maxInputLength"
                       :initial-values="initialValues"
                       :tags="true"
                       :id="field.id"
                       :name="field.name"
                       :required="field.validation.required"
                       :disabled="disabled"
                       :multiple="true"
                       :class="{'has-error': field.errors.length > 0}"
                       @select="selectItem"
                       @unselect="unselectItem">
    </dynamic-selection>
  </base-field>
</template>

<script>
export default {
  data: function() {
    return {
      initialValues: null
    }
  },
  props: {
    field: Object,
    endpoint: String,
    disabled: {
      type: Boolean,
      default: false
    },
    placeholder: {
      type: String,
      default: 'Enter or search for tags'
    },
    maxInputLength: {
      type: Number,
      default: null
    }
  },
  methods: {
    selectItem: function(item) {
      this.$emit('select', item);
      this.$el.dispatchEvent(new Event('change', {bubbles: true}));
    },
    unselectItem: function(item) {
      this.$emit('unselect', item);
      this.$el.dispatchEvent(new Event('change', {bubbles: true}));
    }
  },
  beforeMount: function() {
    this.initialValues = this.field.initial;
  }
};
</script>
