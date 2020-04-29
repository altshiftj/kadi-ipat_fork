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
  <div class="form-group" :class="{'required': field.validation.required}">
    <label class="form-control-label" :for="field.id">{{ field.label }}</label>

    <slot :errors="errors" :has-error="hasError"></slot>

    <div v-for="error in errors" class="invalid-feedback">{{ error }}</div>
    <small class="form-text text-muted" v-if="errors.length === 0">{{ field.description }}</small>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      errors: [],
      maxLengthExceeded: false,
      maxLengthMsg: null
    }
  },
  props: {
    field: Object
  },
  methods: {
    validateMaxLength: function(data) {
      if (this.field.validation.max) {
        if (data.length > this.field.validation.max) {
          if (!this.maxLengthExceeded) {
            this.maxLengthExceeded = true;
            this.errors.push(this.maxLengthMsg);
          }
        } else {
          if (this.maxLengthExceeded) {
            this.maxLengthExceeded = false;
            kadi.utils.removeFromList(this.errors, this.maxLengthMsg);
          }
        }
      }
    },
    validate: function(data) {
      this.validateMaxLength(data);
    }
  },
  computed: {
    hasError: function() {
      return this.errors.length > 0;
    }
  },
  mounted: function() {
    this.field.errors.forEach(error => this.errors.push(error));

    if (this.field.validation.max) {
      this.maxLengthMsg = i18n.t('maxFieldLengthExceeded', {maxLength: this.field.validation.max});
      // Assuming the message set via server-side validation is the same.
      if (this.errors.indexOf(this.maxLengthMsg) !== -1) {
        this.maxLengthExceeded = true;
      }
    }
  }
};
</script>
