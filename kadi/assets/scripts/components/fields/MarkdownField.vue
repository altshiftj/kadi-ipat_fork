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
    <markdown-editor :id="field.id"
                     :name="field.name"
                     :required="field.validation.required"
                     :classes="classes"
                     :initial-value="field.data"
                     @input="input = $event">
    </markdown-editor>
  </base-field>
</template>

<script>
export default {
  data: function() {
    return {
      input: this.field.data
    }
  },
  props: {
    field: Object
  },
  computed: {
    classes: function() {
      return this.field.errors.length > 0 ? 'has-error' : '';
    }
  },
  watch: {
    input: function() {
      this.$emit('input', this.input);
    }
  }
};
</script>
