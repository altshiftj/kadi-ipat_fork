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

import 'regenerator-runtime';
import Rete from 'rete';
import AreaPlugin from 'rete-area-plugin';
import ConnectionPlugin from 'rete-connection-plugin';
import ConnectionMasteryPlugin from 'rete-connection-mastery-plugin';
import ContextMenuPlugin from 'rete-context-menu-plugin';
import VueRenderPlugin from 'rete-vue-render-plugin';

import WorkflowEditor from 'scripts/lib/workflows/WorkflowEditor';
import Menu from 'scripts/lib/workflows/Menu.vue';

import IntComponent from 'scripts/lib/workflows/components/IntComponent';
import FloatComponent from 'scripts/lib/workflows/components/FloatComponent';
import StringComponent from 'scripts/lib/workflows/components/StringComponent';
import DynamicComponent from 'scripts/lib/workflows/components/DynamicComponent';
import FileOutComponent from 'scripts/lib/workflows/components/FileOutComponent';
import FileInComponent from 'scripts/lib/workflows/components/FileInComponent';
import UserInputTextComponent from 'scripts/lib/workflows/components/UserInputTextComponent';
import UserInputFileComponent from 'scripts/lib/workflows/components/UserInputFileComponent';
import UserInputCropImagesComponent from 'scripts/lib/workflows/components/UserInputCropImagesComponent';
import CustomComponent from 'scripts/lib/workflows/components/CustomComponent';

import scalardata2image from 'scripts/lib/workflows/xml/scalardata2image';
import fieldtransformData from 'scripts/lib/workflows/xml/fieldtransform';
import volumeData from 'scripts/lib/workflows/xml/volume';
import infile2simgeoData from 'scripts/lib/workflows/xml/infile2simgeo';
import toolcombineData from 'scripts/lib/workflows/xml/toolcombine';
import StartReportData from 'scripts/lib/workflows/xml/StartReport';
import TextReportData from 'scripts/lib/workflows/xml/TextReport';
import EndReportData from 'scripts/lib/workflows/xml/EndReport';
import ImageJMacroData from 'scripts/lib/workflows/xml/ImageJMacro';
import mkdirData from 'scripts/lib/workflows/xml/systemMkdir';

import 'styles/workflows/workflow-editor.scss';

const version = 'kadi@0.1.0';

const container = document.getElementById('editor');
const editor = new WorkflowEditor(version, container);
const engine = new Rete.Engine(version);

window.editor = editor;

editor.use(AreaPlugin);
editor.use(ConnectionPlugin);
editor.use(VueRenderPlugin);
editor.use(ConnectionMasteryPlugin);

editor.use(ContextMenuPlugin, {
  vueComponent: Menu,
  searchBar: false,
  delay: 10,
  items: {
    'Debug': {
      // eslint-disable-next-line no-console
      'Dump JSONflow': () => console.log(editor.toJSON()),
      // eslint-disable-next-line no-console
      'Dump JSONrete': () => console.log(editor.toJSONrete()),
    },
  },
  allocate(component) {
    if (component.componentType === 'ToolNode') {
      return ['+ Tool'];
    } else if (component.componentType === 'InputOutput') {
      return ['+ Input/Output'];
    } else if (component.componentType === 'PromptNode') {
      return ['+ Prompt'];
    }
    return ['+ Source'];
  },
  rename(component) {
    return component.name;
  },
});

editor.on('process nodecreated noderemoved connectioncreated connectionremoved', async() => {
  // This flag is set when calling fromJSON, in which case we can ignore the events.
  if (editor.silent) {
    return;
  }

  await engine.abort();
  await engine.process(editor.toJSONrete());
});

editor.on('click', () => {
  editor.selected.clear();
  editor.nodes.map((n) => n.update());
});

editor.on('zoom', ({source}) => {
  return source !== 'dblclick';
});

editor.view.resize();

const numSocket = new Rete.Socket('num');
const strSocket = new Rete.Socket('str');
const flagSocket = new Rete.Socket('bool');
const depSocket = new Rete.Socket('dep');

const anyTypeSocket = new Rete.Socket('any');
anyTypeSocket.combineWith(numSocket);
anyTypeSocket.combineWith(strSocket);
anyTypeSocket.combineWith(flagSocket);

const intComponent = new IntComponent(numSocket);
const floatComponent = new FloatComponent(numSocket);
const strComponent = new StringComponent(strSocket);
const flagComponent = new DynamicComponent(flagSocket);
const fileOutComponent = new FileOutComponent(strSocket, flagSocket, depSocket, anyTypeSocket);
const fileInComponent = new FileInComponent(strSocket, depSocket, anyTypeSocket);
const userInputTextComponent = new UserInputTextComponent(strSocket, depSocket);
const userInputFileComponent = new UserInputFileComponent(strSocket, depSocket);
const userInputCropImagesComponent = new UserInputCropImagesComponent(strSocket, depSocket);

const customComponentSockets = [numSocket, strSocket, flagSocket, depSocket, anyTypeSocket];
const customComponent = new CustomComponent(scalardata2image, ...customComponentSockets);
const fieldtransform = new CustomComponent(fieldtransformData, ...customComponentSockets);
const volume = new CustomComponent(volumeData, ...customComponentSockets);
const infile2simgeo = new CustomComponent(infile2simgeoData, ...customComponentSockets);
const toolcombine = new CustomComponent(toolcombineData, ...customComponentSockets);
const StartReport = new CustomComponent(StartReportData, ...customComponentSockets);
const TextReport = new CustomComponent(TextReportData, ...customComponentSockets);
const EndReport = new CustomComponent(EndReportData, ...customComponentSockets);
const ImageJMacro = new CustomComponent(ImageJMacroData, ...customComponentSockets);
const mkdir = new CustomComponent(mkdirData, ...customComponentSockets);

[
  intComponent,
  floatComponent,
  strComponent,
  flagComponent,
  fileOutComponent,
  fileInComponent,
  userInputTextComponent,
  userInputFileComponent,
  userInputCropImagesComponent,
  customComponent,
  fieldtransform,
  volume,
  infile2simgeo,
  toolcombine,
  StartReport,
  TextReport,
  EndReport,
  ImageJMacro,
  mkdir,
].forEach((c) => {
  editor.register(c);
  engine.register(c);
});

new Vue({
  el: '#vm',
  data: {
    name: '',
    unsavedChangesMsg: 'Are you sure you want to discard all current changes?',
    currentWorkflow: null,
    loadingWorkflow: false,
    requestInProgress: false,
    unsavedChanges: false,
  },
  methods: {
    resetEditor() {
      editor.silent = true;
      editor.clear();
      editor.silent = false;
      this.currentWorkflow = null;
      this.unsavedChanges = false;
      this.name = 'Untitled workflow';
    },

    updateCurrentWorkflow(workflow) {
      this.currentWorkflow = workflow;
      this.unsavedChanges = false;
      this.name = workflow.name;
    },

    discardChanges() {
      if (this.unsavedChanges && !confirm(this.unsavedChangesMsg)) {
        return;
      }

      this.resetEditor();
    },

    saveChanges(asCopy = false) {
      this.requestInProgress = true;

      let method = null;
      let endpoint = null;
      let msg = '';

      if (this.currentWorkflow !== null && !asCopy) {
        method = axios.patch;
        endpoint = this.currentWorkflow._actions.edit;
        msg = 'Workflow updated successfully.';
      } else {
        method = axios.post;
        endpoint = kadi.js_resources.new_workflow_endpoint;
        msg = 'Workflow saved successfully.';
      }

      method(endpoint, {name: this.name, data: editor.toJSON()})
        .then((response) => {
          this.updateCurrentWorkflow(response.data);
          kadi.alert(msg, {type: 'success'});
        })
        .catch((error) => {
          if (error.request.status === 400) {
            kadi.alert('Invalid name or workflow data.');
          } else {
            kadi.alert('Error saving workflow.', {xhr: error.request});
          }
        })
        .finally(() => this.requestInProgress = false);
    },

    loadWorkflow(endpoint) {
      if (this.unsavedChanges && !confirm(this.unsavedChangesMsg)) {
        return;
      }

      this.loadingWorkflow = false;

      axios.get(endpoint)
        .then((response) => {
          editor.fromJSON(response.data.data)
            .then((success) => {
              if (!success) {
                kadi.alert('Could not fully reconstruct workflow.', {type: 'warning'});
              }
            })
            .catch(() => kadi.alert('Error parsing workflow data.'))
            .finally(() => {
              AreaPlugin.zoomAt(editor);
              this.updateCurrentWorkflow(response.data);
            });
        })
        .catch((error) => kadi.alert('Error loading workflow.', {xhr: error.request}));
    },

    deleteWorkflow() {
      const msg = `Are you sure you want to delete '${this.currentWorkflow.name}'?`;
      if (!confirm(msg)) {
        return;
      }

      this.requestInProgress = true;

      axios.delete(this.currentWorkflow._actions.remove)
        .then(() => {
          this.resetEditor();
          kadi.alert('Workflow deleted successfully.', {type: 'success'});
        })
        .catch((error) => kadi.alert('Error deleting workflow.', {xhr: error.request}))
        .finally(() => this.requestInProgress = false);
    },

    downloadWorkflow() {
      this.$refs.download.click();
    },

    resetView() {
      AreaPlugin.zoomAt(editor);
    },

    toggleFullscreen() {
      const editorWrapper = document.getElementById('editor-wrapper');
      const editorContainer = document.getElementById('editor-container');
      const isFullscreen = document.fullScreen || document.mozFullScreen || document.webkitIsFullScreen;

      if (!isFullscreen) {
        editorWrapper.requestFullscreen();
        editorWrapper.style.borderRadius = '0';
        editorContainer.style.height = '100vh';
      } else {
        document.exitFullscreen();
        editorWrapper.style.borderRadius = '0.25rem';
        editorContainer.style.height = '75vh';
      }
    },
  },
  computed: {
    toolbarBtnClass() {
      return 'btn btn-sm btn-light text-primary';
    },
  },
  mounted() {
    this.resetEditor();

    // TODO: Needs another event when changing controls (could propably be done easiest in a custom node).
    editor.on('nodecreated noderemoved connectioncreated connectionremoved nodetranslated', () => {
      this.unsavedChanges = true;
    });

    // In case the fullscreen is exited using the escape key.
    window.addEventListener('fullscreenchange', () => {
      const isFullscreen = document.fullScreen || document.mozFullScreen || document.webkitIsFullScreen;
      if (!isFullscreen) {
        document.getElementById('editor-wrapper').style.borderRadius = '0.25rem';
        document.getElementById('editor-container').style.height = '75vh';
      }

      setTimeout(() => this.resetView(), 200);
    });

    /* eslint-disable consistent-return */
    window.addEventListener('beforeunload', (e) => {
      if (this.unsavedChanges) {
        e.preventDefault();
        (e || window.event).returnValue = '';
        return '';
      }
    });
    /* eslint-enable consistent-return */

    if (kadi.js_resources.current_workflow) {
      this.loadWorkflow(kadi.js_resources.current_workflow);
    }
  },
});
