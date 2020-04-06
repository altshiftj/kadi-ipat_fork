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
    <div class="mt-2">
      <draggable :list="extras"
                 :group="{name: 'extras'}"
                 :force-fallback="true"
                 scroll-sensitivity="100"
                 handle=".sort-handle">

        <div v-for="(extra, index) in extras" :key="`${extra.id}`">
          <extra-field :extra="extra"
                       :index="index"
                       :toggle-copy="toggleCopy"
                       :nested-type="nestedType"
                       :depth="depth"
                       @remove-extra="removeExtra(extra)"
                       @copy-extra="copyExtra(extra)"
                       @init-nested-value="initNestedValue(extra)">
          </extra-field>
        </div>
      </draggable>
    </div>

    <div class="row">
      <div class="col-sm-3">
        <button type="button" class="btn btn-link text-muted p-0" tabindex="-1" @click="addExtra(null)">
          <i class="fa fa-plus mr-1"></i>
          Add field
        </button>
      </div>

      <div class="col-sm-9">
        <slot></slot>
      </div>
    </div>
  </div>
</template>

<script>
import draggable from 'vuedraggable';

export default {
  components: {
    draggable,
  },
  props: {
    extras: Array,
    toggleCopy: Boolean,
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
    getExtraFormdata: function(extra=null, nestedType=null) {
      const extraFormdata = {
        id: kadi.utils.randomAlnum(), // Unique key for v-for, so there are no issues when reordering extras.
        key: {value: '', errors: []},
        value: {value: '', errors: []},
        unit: {value: '', errors: []},
        type: {value: 'str', errors: []}
      };

      // Deep copy the extra.
      if (extra) {
        // Assume the extra is formatted as formdata if the key is an object.
        const isFormdata = typeof extra.key === 'object';
        if (isFormdata) {
          extraFormdata.key.errors = extra.key.errors;
          extraFormdata.value.errors = extra.value.errors;
          extraFormdata.unit.errors = extra.unit.errors;
          extraFormdata.type.errors = extra.type.errors;
        }

        extraFormdata.key.value = isFormdata ? extra.key.value : (extra.key || '');
        extraFormdata.unit.value = isFormdata ? extra.unit.value : (extra.unit || '');
        extraFormdata.type.value = isFormdata ? extra.type.value : extra.type;

        const value = isFormdata ? extra.value.value : extra.value;
        if (['dict', 'list'].includes(extraFormdata.type.value)) {
          // The nested value should not be shown in an input, but this has to be handled in the input itself.
          extraFormdata.value.value = [];
          value.forEach(extra => {
            extraFormdata.value.value.push(this.getExtraFormdata(extra, extraFormdata.type.value));
          });
        } else {
          extraFormdata.value.value = value;
        }
      }

      return extraFormdata;
    },
    addExtra: function(extra) {
      this.extras.push(this.getExtraFormdata(extra));
    },
    addExtras: function(extras) {
      extras.forEach(extra => this.addExtra(extra));
    },
    removeExtra: function(extra) {
      kadi.utils.removeFromList(this.extras, extra);
    },
    removeExtras: function() {
      // Yes, this actually works and does not modify the prop directly.
      this.extras.length = 0;
    },
    copyExtra: function(extra) {
      const index = this.extras.indexOf(extra);
      const copy = this.getExtraFormdata(extra);
      this.extras.splice(index, 0, copy);
    },
    initNestedValue: function(extra) {
      extra.value.value = [this.getExtraFormdata()];
    }
  }
};
</script>
