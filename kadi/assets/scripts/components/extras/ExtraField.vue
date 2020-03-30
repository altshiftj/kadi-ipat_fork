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
  <div class="form-group">
    <div class="form-row">
      <div class="col-xl-4 mb-1 mb-xl-0">
        <div class="input-group input-group-sm">
          <div class="input-group-prepend">
            <span class="input-group-text">Key</span>
          </div>
          <input name="extra_key"
                 type="text"
                 class="form-control"
                 v-model="extra.key.value"
                 :class="{'has-error': extra.key.errors.length > 0, 'font-weight-bold': isNestedType}"
                 :readonly="nestedType === 'list'"
                 :tabindex="nestedType === 'list' ? -1 : 0">
        </div>
        <div class="invalid-feedback" v-for="error in extra.key.errors">{{ error }}</div>
      </div>

      <div class="mb-1 mb-xl-0" :class="{'col-xl-3': showUnit, 'col-xl-5': !showUnit}">
        <div class="input-group input-group-sm">
          <div class="input-group-prepend">
            <span class="input-group-text">Value</span>
          </div>

          <input name="extra_value"
                 type="text"
                 class="form-control"
                 v-model="isNestedType ? '' : extra.value.value"
                 :class="{'has-error': extra.value.errors.length > 0}"
                 :readonly="isNestedType"
                 :tabindex="isNestedType ? -1 : 0"
                 v-if="!['bool', 'date'].includes(extra.type.value)">

          <div class="input-group-append" v-if="['int', 'float'].includes(extra.type.value) && !showUnit">
            <button type="button"
                    class="btn btn-light text-muted"
                    tabindex="-1"
                    :class="{'has-error': extra.value.errors.length > 0}"
                    @click="toggleUnit(true)">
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

          <input type="hidden" name="extra_value" :value="extra.value.value" v-if="extra.type.value === 'date'">
          <date-time-picker :class="{'has-error': extra.value.errors.length > 0}"
                            :initial-value="extra.value.value"
                            @alt-input="extra.value.value = $event"
                            v-if="extra.type.value === 'date'">
          </date-time-picker>
        </div>
        <div class="invalid-feedback" v-for="error in extra.value.errors">{{ error }}</div>
      </div>

      <div class="col-xl-2 mb-1 mb-xl-0" v-show="showUnit">
        <div class="input-group input-group-sm">
          <div class="input-group-prepend">
            <span class="input-group-text">Unit</span>
          </div>
          <input name="extra_unit"
                 type="text"
                 class="form-control"
                 v-model="extra.unit.value">

          <div class="input-group-append">
            <button type="button" class="btn btn-light text-muted" tabindex="-1" @click="toggleUnit(false)">
              <i class="fa fa-times"></i>
            </button>
          </div>
        </div>
        <div class="invalid-feedback" v-for="error in extra.unit.errors">{{ error }}</div>
      </div>

      <div class="col-xl-2 mb-1 mb-xl-0">
        <select name="extra_type"
                class="custom-select custom-select-sm"
                tabindex="-1"
                v-model="extra.type.value"
                :class="{'has-error': extra.type.errors.length > 0}"
                @change="changeType">

          <option value="str">String</option>
          <option value="int">Integer</option>
          <option value="float">Float</option>
          <option value="bool">Boolean</option>
          <option value="date">Date</option>
          <option value="dict">Dictionary</option>
          <option value="list">List</option>
        </select>
        <div class="invalid-feedback" v-for="error in extra.type.errors">{{ error }}</div>
      </div>

      <input name="extra_depth" type="hidden" :value="depth">

      <div class="col-xl-1">
        <div class="btn-group w-100 pr-0 pr-xl-2">
          <span class="btn btn-sm btn-light text-primary no-hover sort-handle">
            <i class="fa fa-sort"></i>
          </span>
          <button type="button" class="btn btn-sm btn-light text-primary" tabindex="-1" @click="$emit('remove-extra')">
            <i class="fa fa-times"></i>
          </button>
        </div>
      </div>
    </div>

    <div class="card mt-2 pl-2 pt-2 pb-2 no-border-right" :class="{'bg-light': depth % 2 == 1}" v-if="isNestedType">
      <extra-metadata :extras="extra.value.value" :nested-type="extra.type.value" :depth="depth + 1">
      </extra-metadata>
    </div>
  </div>
</template>

<style scoped>
.no-hover:hover {
  background-color: #f7f7f7;
}
</style>

<script>
export default {
  data: function() {
    return {
      showUnit: false,
      prevType: null
    }
  },
  props: {
    extra: Object,
    nestedType: {
      type: String,
      default: null
    },
    depth: {
      type: Number,
      default: 0
    }
  },
  methods: {
    changeType: function() {
      const newType = this.extra.type.value;
      // Nested values are hard-coded to use an empty string as model anyway.
      if (['bool', 'date'].includes(newType) || ['bool', 'date', 'dict', 'list'].includes(this.prevType)) {
        this.extra.value.value = '';
      }
      if (!['int', 'float'].includes(newType)) {
        this.toggleUnit(false);
      }
      if (this.isNestedType) {
        this.$emit('init-nested-value');
      }

      this.prevType = newType;
    },
    toggleUnit: function(showUnit) {
      this.showUnit = showUnit;
      if (!this.showUnit) {
        this.extra.unit.value = '';
      }
    },
    checkUnit: function() {
      if (this.extra.unit.value) {
        this.toggleUnit(true);
      } else {
        this.toggleUnit(false);
      }
    }
  },
  computed: {
    isNestedType: function() {
      return ['dict', 'list'].includes(this.extra.type.value);
    }
  },
  watch: {
    extra: {
      handler: function() {
        this.checkUnit();
        this.prevType = this.extra.type.value;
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
