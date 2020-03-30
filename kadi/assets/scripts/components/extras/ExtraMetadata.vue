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
  <div :class="{'mb-3': !nestedType}">
    <div v-if="!nestedType">
      <label class="form-control-label">{{ label }}</label>
      <popover-toggle toggle-class="btn btn-sm btn-link text-primary" width="350px">
        <template v-slot:toggle>
          <i class="fa fa-question-circle"></i>
        </template>

        <template v-slot:content>
          <p>
            These entries can be used to add additional, arbitrary metadata to a record. Each entry has at least a
            unique key, a type and a corresponding value. The following types can be used:
          </p>
          <dl class="row mb-0">
            <dt class="col-4"><strong>String</strong></dt>
            <dd class="col-8">A single text value.</dd>
            <dt class="col-4"><strong>Integer</strong></dt>
            <dd class="col-8">
              A single integer value. Integer values can optionally have a unit further describing it.
            </dd>
            <dt class="col-4"><strong>Float</strong></dt>
            <dd class="col-8">
              A single floating point value. Float values can optionally have a unit further describing it.
            </dd>
            <dt class="col-4"><strong>Boolean</strong></dt>
            <dd class="col-8">
              A single boolean value which can either be True or False.
            </dd>
            <dt class="col-4"><strong>Date</strong></dt>
            <dd class="col-8">
              A date and time value which is selected from a date picker.
            </dd>
            <dt class="col-4"><strong>Dictionary</strong></dt>
            <dd class="col-8">
              A nested value which can be used to combine multiple values ​​under a single key.
            </dd>
            <dt class="col-4"><strong>List</strong></dt>
            <dd class="col-8">
              A nested value which is similar to dictionaries with the difference that none of the values ​​in a list has
              a key.
            </dd>
          </dl>
        </template>
      </popover-toggle>
    </div>

    <collapse-item :id="id" v-if="nestedType" class="text-muted" tabindex="-1"></collapse-item>

    <div :class="{'collapse show mt-2': nestedType}" :id="id">
      <div ref="extras">
        <draggable :list="extras" handle=".sort-handle" animation="150">
          <div v-for="extra in extras">
            <extra-field :extra="extra"
                         :nested-type="nestedType"
                         :depth="depth"
                         @remove-extra="removeExtra(extra)"
                         @init-nested-value="initNestedValue(extra)">
            </extra-field>
          </div>
        </draggable>
      </div>

      <div class="row">
        <div class="col-sm-3 mb-2 mb-sm-0">
          <button type="button" class="btn btn-link text-muted p-0" tabindex="-1" @click="addExtra()">
            <i class="fa fa-plus mr-1"></i>
            Add field
          </button>
        </div>

        <div class="col-sm-9">
          <slot></slot>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import draggable from 'vuedraggable'

export default {
  data: function() {
    return {
      id: kadi.utils.randAlnum()
    }
  },
  props: {
    extras: {
      type: Array,
      default: () => []
    },
    label: {
      type: String,
      default: 'Extra metadata'
    },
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
    getExtraFormdata: function(extra, nestedType=null) {
      const extraFormdata = {
        key: {value: '', errors: []},
        value: {value: '', errors: []},
        unit: {value: '', errors: []},
        type: {value: 'str', errors: []}
      };

      if (extra) {
        extraFormdata.type.value = extra.type;
        extraFormdata.unit.value = extra.unit ? extra.unit : '';

        if (nestedType === 'list') {
          extraFormdata.key.value = '';
        } else {
          extraFormdata.key.value = extra.key;
        }

        if (['dict', 'list'].includes(extra.type)) {
          // The nested value should not be shown in an input, but this has to be handled in the input itself.
          extraFormdata.value.value = [];
          extra.value.forEach(extra => {
            extraFormdata.value.value.push(this.getExtraFormdata(extra, extraFormdata.type.value));
          });
        } else {
          extraFormdata.value.value = extra.value;
        }
      }

      return extraFormdata;
    },
    addExtra: function(extra=null, isFormdata=false) {
      if (!extra || (extra && !isFormdata)) {
        extra = this.getExtraFormdata(extra);
      }
      this.extras.push(extra);
    },
    addExtras: function(extras, isFormdata=false) {
      extras.forEach(extra => this.addExtra(extra, isFormdata));
    },
    removeExtra: function(extra) {
      kadi.utils.removeFromList(this.extras, extra);
    },
    removeExtras: function() {
      // Yes, this actually works and does not modify the prop directly.
      this.extras.length = 0;
    },
    initNestedValue: function(extra) {
      extra.value.value = [this.getExtraFormdata()];
    }
  }
};
</script>
