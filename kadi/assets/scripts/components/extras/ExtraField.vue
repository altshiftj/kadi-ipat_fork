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
                 :class="{'has-error': extra.key.errors.length > 0}"
                 :readonly="nestedType === 'list'">
        </div>
        <div class="invalid-feedback" v-for="error in extra.key.errors">{{ error }}</div>
      </div>

      <div class="mb-1 mb-xl-0" :class="{'col-xl-3': unitActive, 'col-xl-5': !unitActive}">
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
                 v-if="extra.type.value !== 'bool'">

          <div class="input-group-append" v-if="['int', 'float'].includes(extra.type.value) && !unitActive">
            <button type="button"
                    class="btn btn-light text-muted"
                    :class="{'has-error': extra.value.errors.length > 0}"
                    @click="showUnit(true)">
              <i class="fa fa-plus"></i>
            </button>
          </div>

          <select name="extra_value"
                  class="custom-select"
                  v-model="extra.value.value"
                  :class="{'has-error': extra.value.errors.length > 0}"
                  :readonly="isNestedType"
                  v-if="extra.type.value === 'bool'">

            <option value=""></option>
            <option value="true">True</option>
            <option value="false">False</option>
          </select>
        </div>
        <div class="invalid-feedback" v-for="error in extra.value.errors">{{ error }}</div>
      </div>

      <div class="col-xl-2 mb-1 mb-xl-0" v-show="unitActive">
        <div class="input-group input-group-sm">
          <div class="input-group-prepend">
            <span class="input-group-text">Unit</span>
          </div>
          <input name="extra_unit"
                 type="text"
                 class="form-control"
                 v-model="extra.unit.value">

          <div class="input-group-append">
            <button type="button" class="btn btn-light text-muted" @click="showUnit(false)">
              <i class="fa fa-times"></i>
            </button>
          </div>
        </div>
        <div class="invalid-feedback" v-for="error in extra.unit.errors">{{ error }}</div>
      </div>

      <div class="col-xl-2 mb-1 mb-xl-0">
        <select name="extra_type"
                class="custom-select custom-select-sm"
                v-model="extra.type.value"
                :class="{'has-error': extra.type.errors.length > 0}"
                :readonly="isNestedType"
                @change="changeType">

          <option value="str">String</option>
          <option value="int">Integer</option>
          <option value="float">Float</option>
          <option value="bool">Boolean</option>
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
          <button type="button" class="btn btn-sm btn-light text-primary" @click="$emit('remove-extra')">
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
      unitActive: false,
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

      if (newType === 'bool' || ['bool', 'dict', 'list'].includes(this.prevType)) {
        this.extra.value.value = '';
      }
      if (['dict', 'list'].includes(newType)) {
        this.$emit('add-nested-value');
      }
      if (['str', 'bool', 'dict', 'list'].includes(newType)) {
        this.showUnit(false);
      }

      this.prevType = newType;
    },
    showUnit: function(show) {
      this.unitActive = show;
      if (!this.unitActive) {
        this.extra.unit.value = '';
      }
    },
    checkUnit: function() {
      if (this.extra.unit.value) {
        this.showUnit(true);
      } else {
        this.showUnit(false);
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
      },
      deep: true
    }
  },
  mounted: function() {
    this.checkUnit();
  }
};
</script>
