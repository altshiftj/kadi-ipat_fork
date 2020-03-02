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
      <input type="text"
             class="form-control"
             :id="field.id"
             :name="field.name"
             :required="field.validation.required"
             :disabled="disabled"
             :class="{'has-error': field.errors.length > 0}"
             v-model="input"
             ref="input">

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
    },
    format: {
      type: String,
      default: 'MM dd, yyyy'
    },
    orientation: {
      type: String,
      default: 'bottom'
    },
    startDate: {
      type: Date,
      default: null
    }
  },
  watch: {
    input: function() {
      this.$emit('input', this.input);
    }
  },
  mounted: function() {
    this.input = this.field.data;

    let startDate = this.startDate;
    if (startDate === null) {
      const tomorrow = new Date();
      tomorrow.setDate(tomorrow.getDate() + 1);
      startDate = tomorrow;
    }

    $(this.$refs.input).datepicker({
      format: this.format,
      orientation: this.orientation,
      startDate: startDate,
      autoclose: true
    });
  }
};
</script>
