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
  <div>
    <div class="row">
      <div class="col-xl-4">
        <div class="input-group input-group-sm">
          <div class="input-group-prepend">
            <span class="input-group-text">Key</span>
          </div>
          <input name="extra_key"
                 type="text"
                 class="form-control"
                 v-model="extra.key.value"
                 :class="{'has-error': extra.key.errors.length > 0}">
        </div>
      </div>

      <div :class="{'col-xl-4': showUnit, 'col-xl-6': !showUnit}">
        <div class="input-group input-group-sm">
          <div class="input-group-prepend">
            <span class="input-group-text">Value</span>
          </div>

          <input name="extra_value"
                 type="text"
                 class="form-control"
                 v-model="extra.value.value"
                 :class="{'has-error': extra.value.errors.length > 0}"
                 v-if="extra.type.value !== 'bool'">

          <div class="input-group-append" v-if="['int', 'float'].includes(extra.type.value) && !showUnit">
            <button type="button" class="btn btn-light text-muted" @click="toggleUnit(true)">
              <i class="fa fa-plus"></i>
            </button>
          </div>

          <select name="extra_value"
                  class="custom-select"
                  v-model="extra.value.value"
                  :class="{'has-error': extra.value.errors.length > 0}"
                  v-if="extra.type.value === 'bool'">

            <option value=""></option>
            <option value="true">True</option>
            <option value="false">False</option>
          </select>
        </div>
      </div>

      <div class="col-xl-2" v-show="showUnit">
        <div class="input-group input-group-sm">
          <div class="input-group-prepend">
            <span class="input-group-text">Unit</span>
          </div>
          <input name="extra_unit" type="text" class="form-control" v-model="extra.unit.value">

          <div class="input-group-append">
            <button type="button" class="btn btn-light text-muted" @click="toggleUnit(false)">
              <i class="fa fa-times"></i>
            </button>
          </div>
        </div>
      </div>

      <div class="col-xl-2">
        <select name="extra_type"
                class="custom-select custom-select-sm"
                v-model="extra.type.value"
                :class="{'has-error': extra.type.errors.length > 0}"
                @change="changeType">

          <option value="str">String</option>
          <option value="int">Integer</option>
          <option value="float">Float</option>
          <option value="bool">Boolean</option>
        </select>
      </div>
    </div>

    <div class="invalid-feedback" v-for="error in extra.key.errors">{{ error }}</div>
    <div class="invalid-feedback" v-for="error in extra.value.errors">{{ error }}</div>
    <div class="invalid-feedback" v-for="error in extra.unit.errors">{{ error }}</div>
    <div class="invalid-feedback" v-for="error in extra.type.errors">{{ error }}</div>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      showUnit: false,
      prevType: null
    }
  },
  props: {
    // Mutating attributes of a prop is generally discouraged, but propably harmless and much easier in this case.
    extra: Object
  },
  methods: {
    changeType: function() {
      if (this.extra.type.value === 'bool' || this.prevType === 'bool') {
        this.extra.value.value = '';
      }
      this.prevType = this.extra.type.value;

      if (['str', 'bool'].includes(this.extra.type.value)) {
        this.toggleUnit(false);
      }
    },
    toggleUnit: function(show) {
      this.showUnit = show;
      if (!this.showUnit) {
        this.extra.unit.value = '';
      }
    },
    checkUnit: function() {
      if (this.extra.unit.value) {
        this.showUnit = true;
      } else {
        this.showUnit = false;
      }
    }
  },
  watch: {
    extra: {
      handler: function() {
        this.checkUnit();
      },
      deep: true
    }
  },
  mounted: function() {
    this.checkUnit();
    this.prevType = this.extra.type.value;
  }
};
</script>
