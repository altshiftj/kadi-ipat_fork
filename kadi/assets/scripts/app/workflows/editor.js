import regeneratorRuntime from 'regenerator-runtime';
import Rete from 'rete';
import AreaPlugin from 'rete-area-plugin';
import ConnectionPlugin from 'rete-connection-plugin';
import ContextMenuPlugin from 'rete-context-menu-plugin';
import VueRenderPlugin from 'rete-vue-render-plugin';

/* Workflow node editor */

const container = document.getElementById('editor');
const editor = new Rete.NodeEditor('kadi@0.1.0', container);

editor.use(AreaPlugin);
editor.use(ConnectionPlugin);
editor.use(ContextMenuPlugin); // TODO: Check if mutating the prop can be fixed with a custom Menu component
editor.use(VueRenderPlugin);

editor.view.resize();

async function loadFromJSON(data) {
  await editor.fromJSON(data);
  editor.view.resize();
  AreaPlugin.zoomAt(editor);
}

/* Workflow editor menu */

// TODO
// Detect changes to name or workflow (and warn of destructive operations)
// Error handling and form validation
// Keyboard shortcuts?

new Vue({
  el: '#vm',
  data: {
    name: '',
    currentWorkflow: null,
    loadingWorkflow: false,
    requestInProgress: false,
  },
  methods: {
    resetEditor: function() {
      editor.clear();
      this.currentWorkflow = null;
      this.name = 'Untitled Workflow';
    },
    postNewWorkflow: function() {
      $.ajax({
        url: kadi.js_resources.new_workflow_endpoint,
        method: 'POST',
        data: JSON.stringify({name: this.name, data: editor.toJSON()})
      })
      .done(data => {
        this.updateCurrentWorkflow(data);
        this.requestInProgress = false;
        kadi.alert('Workflow saved successfully.', {type: 'success'})
      })
    },
    updateCurrentWorkflow: function(workflow) {
      this.currentWorkflow = workflow;
      this.name = workflow.name;
    },
    newWorkflow: function() {
      if (confirm('Are you sure you want to discard all current changes?')) {
        this.resetEditor();
      }
    },
    saveWorkflow: function() {
      this.requestInProgress = true;

      if (this.currentWorkflow) {
        $.ajax({
          url: this.currentWorkflow._actions.edit,
          method: 'PATCH',
          data: JSON.stringify({name: this.name, data: editor.toJSON()})
        })
        .done(data => {
          this.updateCurrentWorkflow(data);
          this.requestInProgress = false;
          kadi.alert('Workflow updated successfully.', {type: 'success'});
        })
        .fail(xhr => kadi.alert('Error updating workflow.', {xhr: xhr}));
      } else {
        this.postNewWorkflow();
      }
    },
    saveWorkflowCopy: function() {
      this.requestInProgress = true;
      this.postNewWorkflow();
    },
    loadWorkflow: function(endpoint) {
      this.loadingWorkflow = false;

      $.ajax(endpoint)
      .done(data => {
        loadFromJSON(data.data);
        this.updateCurrentWorkflow(data);
      })
      .fail(xhr => kadi.alert('Error loading workflow.', {xhr: xhr}));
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
        this.requestInProgress = false;
        kadi.alert('Workflow deleted successfully.', {type: 'success'});
      })
      .fail(xhr => kadi.alert('Error removing workflow.', {xhr: xhr}));
    },
    zoomAtWorkflow: function() {
      AreaPlugin.zoomAt(editor);
    },
  },
  mounted: function() {
    this.resetEditor();
  }
});
