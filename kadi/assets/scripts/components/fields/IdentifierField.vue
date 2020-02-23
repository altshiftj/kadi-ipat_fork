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
      <div class="input-group">
        <input type="text"
               class="form-control form-control-sm"
               :id="field.id"
               :name="field.name"
               :required="field.validation.required"
               :class="{'has-error': field.errors.length > 0}"
               v-model="identifier"
               :readonly="!editIdentifier"
               ref="identifier">

        <div class="input-group-append">
          <button type="button"
                  class="input-group-text btn"
                  :class="{'has-error': field.errors.length > 0}"
                  :title="editIdentifier ? 'Revert to default' : 'Edit identifier'"
                  @click="toggleEdit">

            <i class="fa fa-edit" v-if="!editIdentifier"></i>
            <i class="fa fa-undo" v-if="editIdentifier"></i>
          </button>
        </div>
      </div>
    </template>
  </base-field>
</template>

<script>
export default {
  data: function() {
    return {
      identifier: '',
      editIdentifier: false
    }
  },
  props: {
    field: Object,
    input: String,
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
      value = value.substr(0, this.field.validation.max);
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
    if (this.field.data !== '') {
      this.editIdentifier = true;
    }
    this.identifier = this.field.data;
  }
};
</script>
