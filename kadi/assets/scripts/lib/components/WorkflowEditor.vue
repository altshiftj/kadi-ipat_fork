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
    <div class="card editor-container" :class="{'bg-light': !editable}" ref="editorContainer">
      <div class="editor-toolbar mt-1 mr-1" ref="editorToolbar">
        <button title="Reset view" type="button" class="btn btn-link text-muted" @click="resetView">
          <i class="fas fa-eye"></i>
        </button>
        <button title="Toggle fullscreen" type="button" class="btn btn-link text-muted" @click="toggleFullscreen">
          <i class="fas fa-expand"></i>
        </button>
        <button title="Reset editor" type="button" class="btn btn-link text-muted" v-if="editable" @click="resetEditor">
          <i class="fas fa-broom"></i>
        </button>
      </div>
      <div ref="editor"></div>
    </div>
    <slot :editor="editor"></slot>
  </div>
</template>

<style scoped>
.editor-container {
  border: 1px solid #ced4da;
}

.editor-toolbar {
  position: absolute;
  right: 0;
  z-index: 1;
}
</style>

<script>
import 'regenerator-runtime';

import AreaPlugin from 'rete-area-plugin';
import ConnectionPlugin from 'rete-connection-plugin';
import ConnectionMasteryPlugin from 'rete-connection-mastery-plugin';
import ContextMenuPlugin from 'rete-context-menu-plugin';
import VueRenderPlugin from 'rete-vue-render-plugin';

import WorkflowEditor from 'scripts/lib/workflows/editor';
import Menu from 'scripts/lib/workflows/core/Menu.vue';
import controlComponents from 'scripts/lib/workflows/components/control-components';
import fileioComponents from 'scripts/lib/workflows/components/fileio-components';
import sourceComponents from 'scripts/lib/workflows/components/source-components';

import 'styles/workflows/workflow-editor.scss';

export default {
  data() {
    return {
      version: 'kadi@0.1.0',
      editor: null,
      area: null,
      unsavedChanges_: false,
      resizeHandler: null,
      beforeunloadHandler: null,
    };
  },
  props: {
    editable: {
      type: Boolean,
      default: true,
    },
    workflowUrl: {
      type: String,
      default: null,
    },
    unsavedChanges: {
      type: Boolean,
      default: false,
    },
    isRendered: {
      type: Boolean,
      default: true,
    },
  },
  watch: {
    workflowUrl() {
      this.loadWorkflow();
    },
    unsavedChanges() {
      this.unsavedChanges_ = this.unsavedChanges;
    },
    unsavedChanges_() {
      this.$emit('unsaved-changes', this.unsavedChanges_);
    },
    isRendered() {
      this.resizeView(false);
    },
  },
  methods: {
    isFullscreen() {
      return document.fullScreen || document.mozFullScreen || document.webkitIsFullScreen;
    },
    resetView() {
      this.area.zoomAt(this.editor);
    },
    toggleFullscreen() {
      if (this.isFullscreen()) {
        document.exitFullscreen();
      } else {
        this.$refs.editorContainer.requestFullscreen();
      }
    },
    resetEditor() {
      if (!confirm('Are you sure you want to reset the editor?')) {
        return;
      }
      this.editor.clear();
      this.unsavedChanges_ = false;
    },
    resizeView(resetView = true) {
      // In case the component is not marked as rendered from the outside we do not attempt to resize it.
      if (!this.isRendered) {
        return;
      }

      const width = this.$refs.editorContainer.getBoundingClientRect().width;
      if (this.isFullscreen()) {
        this.$refs.editorContainer.style.height = '100vh';
        this.$refs.editorContainer.style.borderRadius = '0';
      } else {
        this.$refs.editorContainer.style.height = `${Math.round(window.innerHeight / window.innerWidth * width)}px`;
        this.$refs.editorContainer.style.borderRadius = '0.25rem';
      }
      this.editor.view.resize();

      if (resetView) {
        this.resetView();
      }
    },
    loadWorkflow() {
      if (!this.workflowUrl) {
        return;
      }

      axios.get(this.workflowUrl)
        .then((response) => {
          // Catch errors in the custom conversion function as well.
          try {
            this.editor.fromFlow(response.data)
              .then((success) => {
                if (!success) {
                  kadi.alert('Could not fully reconstruct workflow.', {type: 'warning'});
                }
              })
              .catch((error) => {
                console.error(error);
                kadi.alert('Error parsing workflow data.');
              })
              .finally(() => this.resetView());
          } catch (error) {
            console.error(error);
            kadi.alert('Error parsing workflow data.');
          }
        });
    },
  },
  mounted() {
    // Disable some events if the editor is not editable.
    if (!this.editable) {
      let handler = (e) => {
        // Do not disable the toolbar.
        if (!Array.from(this.$refs.editorToolbar.getElementsByTagName('*')).includes(e.target)) {
          e.preventDefault();
          e.stopPropagation();
        }
      };
      this.$refs.editorContainer.addEventListener('click', handler, {capture: true});

      handler = (e) => {
        if (e.target !== this.$refs.editor) {
          e.preventDefault();
          e.stopPropagation();
        }
      };
      this.$refs.editorContainer.addEventListener('pointerdown', handler, {capture: true});
      this.$refs.editorContainer.addEventListener('pointerup', handler, {capture: true});

      handler = (e) => {
        e.preventDefault();
        e.stopPropagation();
      };
      this.$refs.editorContainer.addEventListener('dblclick', handler, {capture: true});
      this.$refs.editorContainer.addEventListener('contextmenu', handler, {capture: true});
    }

    this.editor = new WorkflowEditor(this.version, this.$refs.editor);
    this.area = AreaPlugin;

    this.editor.use(AreaPlugin);
    this.editor.use(ConnectionPlugin);
    this.editor.use(VueRenderPlugin);
    this.editor.use(ConnectionMasteryPlugin);
    this.editor.use(ContextMenuPlugin, {
      vueComponent: Menu,
      searchBar: false,
      delay: 10,
      items: {
        'Debug': {
          /* eslint-disable no-console */
          'Dump Flow': () => console.info(this.editor.toFlow()),
          'Dump JSON': () => console.info(this.editor.toJSON()),
          /* eslint-enable no-console */
        },
      },
      allocate(component) {
        switch (component.type) {
        case 'control': return ['Control'];
        case 'io': return ['Input/Output'];
        case 'source': return ['Source'];
        case 'tool': return ['Tool'];
        default: return ['Misc'];
        }
      },
      rename(component) {
        return component.name;
      },
    });

    [...controlComponents, ...fileioComponents, ...sourceComponents].forEach((c) => this.editor.register(c));

    this.editor.bind('controlchanged');
    this.editor.on('controlchanged nodecreated noderemoved connectioncreated connectionremoved nodetranslated', () => {
      if (!this.editor.silent) {
        this.unsavedChanges_ = true;
      }
    });
    this.editor.on('click', () => {
      this.editor.selected.clear();
      this.editor.nodes.map((n) => n.update());
    });
    this.editor.on('zoom', ({source}) => {
      return source !== 'dblclick';
    });

    this.resizeView();
    this.loadWorkflow();

    this.resizeHandler = window.addEventListener('resize', this.resizeView);
    /* eslint-disable consistent-return */
    this.beforeunloadHandler = window.addEventListener('beforeunload', (e) => {
      if (this.unsavedChanges_) {
        e.preventDefault();
        (e || window.event).returnValue = '';
        return '';
      }
    });
    /* eslint-enable consistent-return */
  },
  beforeDestroy() {
    if (this.resizeHandler) {
      window.removeEventListener('resize', this.resizeHandler);
    }
    if (this.beforeunloadHandler) {
      window.removeEventListener('beforeunload', this.beforeunloadHandler);
    }
  },
};
</script>
