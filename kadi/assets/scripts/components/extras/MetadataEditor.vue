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
  <div class="mb-4" tabindex="-1" ref="editor">
    <div class="d-flex justify-content-between mb-2">
      <div>
        <collapse-item :id="id">{{ label }}</collapse-item>

        <popover-toggle toggle-class="btn btn-sm btn-link text-primary ml-2 p-0" width="375px">
          <template v-slot:toggle>
            <i class="fa fa-question-circle"></i>
          </template>

          <template v-slot:content>
            <p>
              An entry's position can be changed by dragging an add-on of any input (e.g. the grey 'Key' label).
              Additionally, the following keyboard shortcuts are supported as long as the editor is in focus:
            </p>
            <dl class="row mb-0">
              <dt class="col-3"><strong>Ctrl+A</strong></dt>
              <dd class="col-9">Add a new entry in the same layer as the current input.</dd>
              <dt class="col-3"><strong>Ctrl+E</strong></dt>
              <dd class="col-9">Toggle the editor/tree view.</dd>
              <dt class="col-3"><strong>Ctrl+X</strong></dt>
              <dd class="col-9">Toggle the remove/copy button.</dd>
              <dt class="col-3"><strong>Ctrl+Y</strong></dt>
              <dd class="col-9">Redo the previous step (up to 10 steps are recorded).</dd>
              <dt class="col-3"><strong>Ctrl+Z</strong></dt>
              <dd class="col-9">Undo the last step (up to 10 steps are recorded).</dd>
            </dl>
          </template>
        </popover-toggle>
      </div>

      <div class="btn-group btn-group-sm">
        <button type="button"
                class="btn btn-link text-muted pt-0"
                title="Undo (Ctrl+Z)"
                tabindex="-1"
                :disabled="!undoable"
                @click="undo">

          <i class="fa fa-undo"></i>
          Undo
        </button>
        <button type="button"
                class="btn btn-link text-muted pt-0"
                title="Redo (Ctrl+Y)"
                tabindex="-1"
                :disabled="!redoable"
                @click="redo">

          <i class="fa fa-redo"></i>
          Redo
        </button>
        <button type="button"
                class="btn btn-link text-muted pt-0"
                title="Clear editor"
                tabindex="-1"
                @click="resetEditor">

          <i class="fa fa-times"></i>
          Clear
        </button>
        <button type="button"
                class="btn btn-link text-muted pt-0"
                title="Toggle view (Ctrl+E)"
                tabindex="-1"
                @click="showTree = !showTree">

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
    </div>

    <div :id="id" class="collapse show">
      <div v-show="!showTree">
        <extra-metadata :extras="extras" :toggle-copy="toggleCopy" @save-checkpoint="saveCheckpoint" ref="extras">
          <div class="form-row align-items-center" v-if="templateEndpoint">
            <div class="offset-xl-7 col-xl-5 mt-2 mt-xl-0">
              <dynamic-selection placeholder="Select a metadata template"
                                 container-classes="select2-sm"
                                 :endpoint="templateEndpoint"
                                 :reset-on-select="true"
                                 @select="loadTemplate">
              </dynamic-selection>
            </div>
          </div>
        </extra-metadata>
      </div>

      <div class="card" v-show="showTree">
        <div class="card-body text-break py-3 px-3">
          <extra-tree-view :extras="extras" @focus-extra="focusExtra"></extra-tree-view>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import undoRedoMixin from 'scripts/mixins/undo-redo-mixin';

export default {
  mixins: [
    undoRedoMixin
  ],
  data: function() {
    return {
      extras: [],
      toggleCopy: false,
      showTree: false,
      numInitialFields: 3
    }
  },
  props: {
    id: {
      type: String,
      default: 'metadata-editor',
    },
    label: {
      type: String,
      default: 'Extra metadata'
    },
    templateEndpoint: {
      type: String,
      default: null
    }
  },
  methods: {
    focusExtra: function(extra) {
      this.showTree = false;
      this.$nextTick(() => this.$refs.extras.focusExtra(extra));
    },
    extraIsEmpty: function(extra) {
      if (extra.key.value === '' && extra.value.value === '' && extra.unit.value === '') {
        return true;
      }
      return false;
    },
    initializeFields: function() {
      for (let i = 0; i < this.numInitialFields; i++) {
        this.$refs.extras.addExtra(null, false);
      }
    },
    initializeEditor: function(extras=null) {
      this.$refs.extras.removeExtras(false);
      if (extras) {
        this.$refs.extras.addExtras(extras, false);
      } else {
        this.initializeFields();
      }
      this.resetCheckpoints();
      this.saveCheckpoint();
    },
    resetEditor: function() {
      const reset = () => {
        this.$refs.extras.removeExtras(false);
        this.initializeFields();
        this.saveCheckpoint();
      }

      // Only reset the editor if it is not in initial state already.
      if (this.extras.length === this.numInitialFields) {
        for (const extra of this.extras) {
          if (!this.extraIsEmpty(extra)) {
            reset();
            return;
          }
        }
      } else {
        reset();
      }
    },
    loadTemplate: function(data) {
      $.ajax(data.endpoint)
      .done(data => {
        const extras = this.extras.slice();
        extras.forEach(extra => {
          // Remove completely empty extras.
          if (this.extraIsEmpty(extra)) {
            this.$refs.extras.removeExtra(extra, false);
          }
        });

        this.$refs.extras.addExtras(data.data);
      })
      .fail(xhr => kadi.alert('Error loading template.', {xhr}));
    },
    keydownHandler: function(e) {
      // Keycodes: 69 = E, 88 = X, 89 = Y, 90 = Z,
      if (e.ctrlKey) {
        if (e.keyCode === 69) {
          e.preventDefault();
          this.showTree = !this.showTree;
          this.$refs.editor.focus();
        } else if (e.keyCode === 88) {
          this.toggleCopy = true;
        } else if (e.keyCode === 89) {
          this.redo();
          this.$refs.editor.focus();
        } else if (e.keyCode === 90) {
          this.undo();
          this.$refs.editor.focus();
        }
      }
    },
    keyupHandler: function(e) {
      if (!e.ctrlKey || e.keyCode == 88) {
        this.toggleCopy = false;
      }
    },
    getCheckpointData: function() {
      const checkpointData = [];
      this.extras.forEach(extra => checkpointData.push(this.$refs.extras.getExtraFormdata(extra)));
      return checkpointData;
    },
    restoreCheckpointData: function(data) {
      this.$refs.extras.removeExtras(false);
      this.$refs.extras.addExtras(data, false);
    },
    verifyCheckpointData: function(currentData, newData) {
      // Dispatch a native change event every time a checkpoint is created.
      this.$el.dispatchEvent(new Event('change', {bubbles: true}));
      return true;
    }
  },
  mounted: function() {
    this.initializeEditor();
    this.$el.addEventListener('keydown', this.keydownHandler);
    this.$el.addEventListener('keyup', this.keyupHandler);
  },
  beforeDestroy() {
    this.$el.removeEventListener('keydown', this.keydownHandler);
    this.$el.removeEventListener('keyup', this.keyupHandler);
  }
};
</script>
