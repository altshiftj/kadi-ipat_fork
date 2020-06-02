/* Copyright 2020 Karlsruhe Institute of Technology
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License. */

import regeneratorRuntime from 'regenerator-runtime';
import Rete from 'rete';
import AreaPlugin from 'rete-area-plugin';
import ConnectionPlugin from 'rete-connection-plugin';
import ContextMenuPlugin from 'rete-context-menu-plugin';
import VueRenderPlugin from 'rete-vue-render-plugin';

/* Workflow node editor */

const container = document.getElementById('editor');
// TODO: Should we make use of this version and tie it to the Kadi version? If so, then we need to see how workflows
// with old versions can be loaded.
const editor = new Rete.NodeEditor('kadi@0.1.0', container);

editor.use(AreaPlugin);
editor.use(ConnectionPlugin);
// TODO: Check if directly mutating the prop can be fixed using a custom Menu component.
editor.use(ContextMenuPlugin);
editor.use(VueRenderPlugin);

editor.view.resize();

// Minimal example
const numSocket = new Rete.Socket('Number value');

class NumComponent extends Rete.Component {
  constructor() {
    super('Number');
  }

  builder(node) {
    let out = new Rete.Output('num', 'Number', numSocket);
    node.addOutput(out);
  }

  worker(node, inputs, outputs) {
    outputs['num'] = node.data.num;
  }
}

const numComponent = new NumComponent();
editor.register(numComponent);

/* Workflow editor menu */

new Vue({
  el: '#vm',
  data: {
    name: '',
    unsavedChangesMsg: 'Are you sure you want to discard all current changes?',
    currentWorkflow: null,
    loadingWorkflow: false,
    requestInProgress: false,
    unsavedChanges: false
  },
  methods: {
    resetEditor: function() {
      editor.clear();
      this.currentWorkflow = null;
      this.unsavedChanges = false;
      this.name = 'Untitled workflow';
    },

    updateCurrentWorkflow: function(workflow) {
      this.currentWorkflow = workflow;
      this.unsavedChanges = false;
      this.name = workflow.name;
    },

    discardChanges: function() {
      if (this.unsavedChanges && !confirm(this.unsavedChangesMsg)) {
        return;
      }

      this.resetEditor();
    },

    saveChanges: function(asCopy=false) {
      this.requestInProgress = true;

      let msg = '';
      const settings = {
        data: JSON.stringify({name: this.name, data: editor.toJSON()})
      }

      if (this.currentWorkflow !== null && !asCopy) {
        msg = 'Workflow updated successfully.';
        settings.url = this.currentWorkflow._actions.edit;
        settings.method = 'PATCH';
      } else {
        msg = 'Workflow saved successfully.';
        settings.url = kadi.js_resources.new_workflow_endpoint;
        settings.method = 'POST';
      }

      $.ajax(settings)
      .done(data => {
        this.updateCurrentWorkflow(data);
        kadi.alert(msg, {type: 'success'})
      })
      .fail(xhr => {
        if (xhr.status === 400) {
          kadi.alert('Invalid name or workflow data.');
        } else {
          kadi.alert('Error saving workflow.', {xhr});
        }
      })
      .always(() => this.requestInProgress = false);
    },

    loadWorkflow: function(endpoint) {
      if (this.unsavedChanges && !confirm(this.unsavedChangesMsg)) {
        return;
      }

      this.loadingWorkflow = false;

      $.ajax(endpoint)
      .done(data => {
        editor.fromJSON(data.data)
        .then(success => {
          if (!success) {
            kadi.alert('Could not fully reconstruct workflow.', {type: 'warning'});
          }
        })
        .catch(() => kadi.alert('Error parsing workflow data.'))
        .finally(() => {
          AreaPlugin.zoomAt(editor);
          this.updateCurrentWorkflow(data);
        });
      })
      .fail(xhr => kadi.alert('Error loading workflow.', {xhr}));
    },

    deleteWorkflow: function() {
      const msg = `Are you sure you want to delete '${this.currentWorkflow.name}'?`;
      if (!confirm(msg)) {
        return;
      }

      this.requestInProgress = true;

      $.ajax({
        url: this.currentWorkflow._actions.remove,
        method: 'DELETE',
      })
      .done(() => {
        this.resetEditor();
        kadi.alert('Workflow deleted successfully.', {type: 'success'});
      })
      .fail(xhr => kadi.alert('Error deleting workflow.', {xhr}))
      .always(() => this.requestInProgress = false);
    },

    zoomAtWorkflow: function() {
      AreaPlugin.zoomAt(editor);
    }
  },
  mounted: function() {
    this.resetEditor();

    // TODO: Needs another event when changing controls (could propably be done easiest in a custom node).
    editor.on('nodecreated noderemoved connectioncreated connectionremoved nodetranslated', () => {
      this.unsavedChanges = true;
    })

    window.addEventListener('beforeunload', e => {
      if (this.unsavedChanges) {
        e.preventDefault();
        (e || window.event).returnValue = '';
        return '';
      }
    });
  }
});
