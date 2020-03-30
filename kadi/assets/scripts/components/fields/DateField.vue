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
    <input type="hidden" :name="field.name" :value="altInput">
    <date-time-picker :id="field.id"
                      :required="field.validation.required"
                      :class="{'has-error': field.errors.length > 0}"
                      :initial-value="field.data"
                      @input="$emit('input', $event)"
                      @alt-input="updateAltInput">
    </date-time-picker>
  </base-field>
</template>

<script>
export default {
  data: function() {
    return {
      altInput: ''
    }
  },
  props: {
    field: Object
  },
  methods: {
    updateAltInput: function(altInput) {
      this.altInput = altInput;
      this.$emit('alt-input', this.altInput);
    }
  }
};
</script>
