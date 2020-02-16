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
  <div class="form-group row required">
    <label class="col-xl-1 col-form-label col-form-label-sm" :for="id">{{ label }}</label>

    <div class="col-xl-11">
      <div class="input-group input-group-sm">
        <input :id="id"
               :name="name"
               type="text"
               required="required"
               v-model="identifier"
               class="form-control"
               :class="{'has-error': errors.length > 0}"
               :readonly="!editIdentifier"
               ref="identifier">

        <div class="input-group-append">
          <button type="button"
                  class="input-group-text btn"
                  :class="{'has-error': errors.length > 0}"
                  @click="toggleEdit">

            <i class="fa fa-edit" v-if="!editIdentifier"></i>
            <i class="fa fa-undo" v-if="editIdentifier"></i>
          </button>
        </div>
      </div>

      <div v-for="error in errors" class="invalid-feedback">{{ error }}</div>
      <small class="form-text text-muted" v-if="errors.length === 0">{{ description }}</small>
    </div>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      editIdentifier: false,
      identifier: ''
    }
  },
  props: {
    input: String,
    label: String,
    id: String,
    name: String,
    errors: Array,
    maxLength: Number,
    initialValue: String,
    description: {
      type: String,
      default: ''
    }
  },
  methods: {
    toggleEdit: function() {
      this.editIdentifier = !this.editIdentifier;
      if (!this.editIdentifier) {
        this.identifier = this.generateIdentifier(this.input);
      }
    },
    generateIdentifier: function(input) {
      let value = input.replace(/[^a-zA-Z0-9-_ ]+/g, '');
      value = value.replace(/[ ]+/g, '-');
      value = value.toLowerCase();
      value = value.substr(0, this.maxLength);
      return value;
    }
  },
  watch: {
    input: function() {
      if (!this.editIdentifier) {
        this.identifier = this.generateIdentifier(this.input);
      }
    },
    identifier: function() {
      const pos = this.$refs.identifier.selectionStart;
      const identifier = this.generateIdentifier(this.identifier);

      if (this.identifier !== identifier) {
        // Prevent the cursor jumping to the end of the input.
        this.$nextTick(() => this.$refs.identifier.selectionEnd = pos);
      }
      this.identifier = identifier;
    }
  },
  mounted: function() {
    if (this.initialValue !== '') {
      this.editIdentifier = true;
    }
    this.identifier = this.initialValue;
  }
};
</script>
