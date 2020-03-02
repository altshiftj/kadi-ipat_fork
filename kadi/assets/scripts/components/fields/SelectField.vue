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
    <template>
      <select class="form-control custom-select"
              :id="field.id"
              :name="field.name"
              :required="field.validation.required"
              :disabled="disabled"
              :class="{'has-error': field.errors.length > 0}"
              v-model="input">

        <option v-for="choice in field.choices" :value="choice[0]">
          {{ choice[1] }}
        </option>
      </select>
    </template>
  </base-field>
</template>

<script>
export default {
  data: function() {
    return {
      input: '',
    }
  },
  props: {
    field: Object,
    disabled: {
      type: Boolean,
      default: false
    }
  },
  watch: {
    input: function() {
      this.$emit('change', this.input);
    }
  },
  mounted: function() {
    let initial = this.field.data;
    if (!initial && this.field.choices.length > 0) {
      initial = this.field.choices[0][0];
    }

    this.input = initial;
  }
};
</script>
