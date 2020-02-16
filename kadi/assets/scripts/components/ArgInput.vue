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
  <div class="form-group row align-items-center" :class="{'required': arg.required}">
    <div class="col-lg-3">
      <label :for="arg.name" class="col-form-label py-0">
        {{ arg.title }} <span class="text-muted">({{ arg.name }})</span>
      </label>
      <br>
      <small class="text-muted">Type: {{ kadi.utils.capitalize(this.arg.arg_type) }}</small>
      <br>
      <small class="text-muted" v-if="defaultValue">Default: {{ defaultValue }}</small>
    </div>

    <div class="col-lg-9">
      <input type="text"
             class="form-control"
             :class="{'has-error': data.error}"
             :id="arg.name"
             :name="arg.name"
             :value="data.input || ''"
             :required="arg.required"
             v-if="!arg.one_of && arg.arg_type !== 'boolean'">

      <select class="custom-select"
              :class="{'has-error': data.error}"
              :id="arg.name"
              :name="arg.name"
              v-if="arg.one_of && arg.arg_type !== 'boolean'">

        <option v-for="value in arg.one_of"
                :value="value"
                :selected="data.input ? data.input === value : arg.default === value">
          {{ value }}
        </option>
      </select>

      <select class="custom-select"
              :class="{'has-error': data.error}"
              :id="arg.name"
              :name="arg.name"
              v-if="arg.arg_type === 'boolean'">

        <option value="true" :selected="data.input ? data.input === 'true' : arg.default === 'true'">True</option>
        <option value="false" :selected="data.input ? data.input === 'false' : arg.default === 'false'">False</option>
      </select>

      <div class="invalid-feedback">{{ data.error }}</div>
      <small class="form-text text-muted">{{ arg.description }}</small>
      <small class="form-text text-muted" v-if="arg.nargs > 1">
        {{ arg.nargs }} values required (values can be split using whitespace).
      </small>
      <small class="form-text text-muted" v-if="arg.nargs === -1">
        Arbitrary number of values allowed (values can be split using whitespace).
      </small>
    </div>
  </div>
</template>

<script>
export default {
  props: {
    arg: Object,
    data: Object
  },
  computed: {
    defaultValue: function() {
      let defaultValue = this.arg.default;
      if (Array.isArray(this.arg.default)) {
        defaultValue = `[${this.arg.default.join(' ')}]`;
      }
      return defaultValue;
    }
  }
};
</script>
