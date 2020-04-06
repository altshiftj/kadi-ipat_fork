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
  <div class="mb-4">
    <keyboard-event @keydown="keydown" @keyup="keyup"></keyboard-event>

    <div class="d-flex justify-content-between mb-2">
      <div>
        <collapse-item id="metadata-editor" style="color: #212529;">
          <label class="form-control-label pointer">{{ label }}</label>
        </collapse-item>

        <popover-toggle toggle-class="btn btn-sm btn-link text-primary ml-2 p-0" width="375px">
          <template v-slot:toggle>
            <i class="fa fa-question-circle"></i>
          </template>

          <template v-slot:content>
            <p>
              These entries can be used to add additional, arbitrary metadata to a record. Each entry has at least a
              unique key, a type and a corresponding value. The following types can be used:
            </p>
            <dl class="row mb-0">
              <dt class="col-3"><strong>String</strong></dt>
              <dd class="col-9">A single text value.</dd>
              <dt class="col-3"><strong>Integer</strong></dt>
              <dd class="col-9">
                A single integer value. Integer values can optionally have a unit further describing it.
              </dd>
              <dt class="col-3"><strong>Float</strong></dt>
              <dd class="col-9">
                A single floating point value. Float values can optionally have a unit further describing it.
              </dd>
              <dt class="col-3"><strong>Boolean</strong></dt>
              <dd class="col-9">
                A single boolean value which can either be True or False.
              </dd>
              <dt class="col-3"><strong>Date</strong></dt>
              <dd class="col-9">
                A date and time value which is selected from a date picker.
              </dd>
              <dt class="col-3"><strong>Dictionary</strong></dt>
              <dd class="col-9">
                A nested value which can be used to combine multiple values ​​under a single key.
              </dd>
              <dt class="col-3"><strong>List</strong></dt>
              <dd class="col-9">
                A nested value which is similar to dictionaries with the difference that none of the values ​​in a list
                has a key.
              </dd>
            </dl>

            <hr>

            <p>
              An entry's position can be changed by dragging an add-on of any input (e.g. the grey 'Key' label).
              Additionally, the following keyboard shortcuts are supported:
            </p>
            <dl class="row mb-0">
              <dt class="col-4"><strong>Ctrl</strong></dt>
              <dd class="col-8">Toggle delete/copy button.</dd>
              <dt class="col-4"><strong>Ctrl+E</strong></dt>
              <dd class="col-8">Toggle tree/editor view.</dd>
            </dl>
          </template>
        </popover-toggle>
      </div>
      <button type="button" class="btn btn-link text-muted p-0" tabindex="-1" @click="showTree = !showTree">
        <span v-if="!showTree">
          <i class="fa fa-list mr-1"></i>
          Tree view
        </span>
        <span v-else>
          <i class="fa fa-edit mr-1"></i>
          Editor view
        </span>
      </button>
    </div>

    <div id="metadata-editor" class="collapse show">
      <div v-show="!showTree">
        <extra-metadata :extras="extras" :toggle-copy="toggleCopy" ref="extras">
          <slot></slot>
        </extra-metadata>
      </div>

      <div class="card" v-if="showTree">
        <div class="card-body text-break py-3 px-3">
          <extra-tree-view :extras="extras" @focus-extra="focusExtra($event)"></extra-tree-view>
        </div>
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
  data: function() {
    return {
      extras: [],
      toggleCopy: false,
      showTree: false
    }
  },
  props: {
    label: {
      type: String,
      default: 'Extra metadata'
    }
  },
  methods: {
    addExtra: function(extra=null) {
      this.$refs.extras.addExtra(extra);
    },
    addExtras: function(extras) {
      this.$refs.extras.addExtras(extras);
    },
    removeExtra: function(extra) {
      this.$refs.extras.removeExtra(extra);
    },
    removeExtras: function() {
      this.$refs.extras.removeExtras();
    },
    focusExtra: function(extra) {
      this.showTree = false;
      this.$nextTick(() => extra.input.focus());
    },
    keydown: function(e) {
      if (e.ctrlKey) {
        if (e.keyCode === 69) {
          e.preventDefault();
          this.showTree = !this.showTree;
        } else {
          this.toggleCopy = true;
        }
      }
    },
    keyup: function(e) {
      if (!e.ctrlKey) {
        this.toggleCopy = false;
      }
    }
  }
};
</script>
