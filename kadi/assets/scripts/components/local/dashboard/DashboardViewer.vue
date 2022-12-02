<!-- Copyright 2022 Karlsruhe Institute of Technology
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

    <dashboard-panel-settings ref="panelSettings"
                              :panel="editedPanel"
                              @update-panel-settings="updatePanelSettings">
    </dashboard-panel-settings>

    <div v-if="!inEditMode" class="row">
      <div class="col-md-8">
        <div v-if="isEditable">
          <button class="btn btn-sm btn-primary my-1" @click="newDashboard">
            <i class="fa-solid fa-plus"></i>
            {{ $t('New') }}
          </button>
          <button class="btn btn-sm btn-primary my-1" v-if="selectedDashboardFile" @click="enterEditMode">
            <i class="fa-solid fa-pencil"></i>
            {{ $t('Edit') }}
          </button>
          <button class="btn btn-sm btn-primary my-1" v-if="selectedDashboardFile" @click="deleteDashboard">
            <i class="fa-solid fa-trash"></i>
            {{ $t('Delete') }}
          </button>
        </div>
      </div>

      <div class="col-md-4 d-flex align-items-center" v-if="!dashboardFiles_ || dashboardFiles_.length">
        <span class="text-muted mr-2">Dashboards:</span>
        <select class="custom-select custom-select-sm"
                v-model="selectedDashboardFile">
          <option v-for="dashboardFile in dashboardFiles_"
                  :key="dashboardFile.name"
                  :value="dashboardFile">
            {{ dashboardFile.name }}
          </option>
        </select>
      </div>
    </div>

    <div class="row" v-if="inEditMode">
      <div class="col-md-6">
        <button class="btn btn-sm btn-primary my-1" @click="saveDashboard" :disabled="!unsavedChanges_">
          <i class="fa-solid fa-floppy-disk"></i>
          {{ $t('Save') }}
        </button>
        <button class="btn btn-sm btn-primary my-1" @click="undo" :disabled="!undoable">
          <i class="fa-solid fa-rotate-left"></i>
          {{ $t('Undo') }}
        </button>
        <button class="btn btn-sm btn-primary my-1" @click="redo" :disabled="!redoable">
          <i class="fa-solid fa-rotate-right"></i>
          {{ $t('Redo') }}
        </button>
        <button class="btn btn-sm btn-primary my-1" @click="cancelEditMode">
          <i class="fa-solid fa-ban"></i>
          {{ $t('Cancel') }}
        </button>
      </div>

      <div class="col-md-4 d-flex align-items-center">
        <span class="text-muted mr-2">Name:</span>
        <input class="form-control form-control-sm" v-model="activeDashboard.name" />
      </div>

      <div class="col-md-2 d-md-flex justify-content-end">
        <button type="button" class="btn btn-sm btn-light dropdown-toggle" data-toggle="dropdown">
          {{ $t('Add panel') }}
        </button>
        <div class="dropdown-menu">
          <a v-for="(availablePanel, i) in availablePanels"
             :key="i"
             class="dropdown-item"
             href="#"
             @click="addPanel(availablePanel)">
            {{ availablePanel.name }}
          </a>
        </div>
      </div>
    </div>

    <hr>

    <div class="text-center" v-if="state === 'empty'">
      {{ $t('No dashboards available.') }}
    </div>
    <div class="text-center" v-else-if="state === 'loading'">
      <i class="fa-solid fa-circle-notch fa-spin h3"></i>
    </div>
    <div v-else-if="state === 'loaded'">
      <grid-layout :class="{'grid-lines': inEditMode}"
                   :layout.sync="activeDashboard.panels"
                   :col-num="12"
                   :row-height="50"
                   :is-draggable="true"
                   :is-resizable="true"
                   :is-mirrored="false"
                   :vertical-compact="false"
                   :prevent-collision="true"
                   :margin="[0, 0]"
                   :use-css-transforms="true">

        <dashboard-panel v-for="panel in activeDashboard.panels"
                         :key="panel.i"
                         :panel="panel"
                         :editable="inEditMode"
                         @show-panel-settings="showPanelSettings"
                         @remove-panel="removePanel">
        </dashboard-panel>

      </grid-layout>
    </div>

  </div>
</template>

<style scoped lang="scss">
  $col-num: 12;
  $row-height: 50px;

  .grid-lines {
    background-image:
      repeating-linear-gradient(#ccc 0 1px, transparent 1px 100%),
      repeating-linear-gradient(90deg, #ccc 0 1px, transparent 1px 100%);
    background-size: calc(100%/$col-num) $row-height;
    border-right: 1px solid #ccc;
    border-bottom: 1px solid #ccc;
  }

  ::v-deep .vue-grid-item.vue-grid-placeholder {
    background: green !important;
    border-radius: 0.5rem;
  }
</style>

<script>
import DirectUpload from 'scripts/lib/uploads/direct.js';
import undoRedoMixin from 'scripts/components/mixins/undo-redo-mixin';
import VueGridLayout from 'vue-grid-layout';
import DashboardPanel from 'scripts/components/local/dashboard/DashboardPanel.vue';
import DashboardPanelSettings from 'scripts/components/local/dashboard/DashboardPanelSettings.vue';

export default {
  components: {
    GridLayout: VueGridLayout.GridLayout,
    DashboardPanel,
    DashboardPanelSettings,
  },
  mixins: [undoRedoMixin],
  data() {
    return {
      activeDashboard: {
        name: 'dashboard',
        panels: [],
      },
      editModeDashboard: {
        name: 'dashboard',
        panels: [],
      },
      editedPanel: null,
      state: 'empty',
      inEditMode: false,
      directUpload: null,
      selectedDashboardFile: null,
      dashboardFiles_: [],
      availablePanels: [],
      unsavedChanges_: false,
    };
  },
  props: {
    dashboardFiles: Array,
    directUploadEndpoint: String,
    unsavedChanges: {
      type: Boolean,
      default: false,
    },
  },
  watch: {
    selectedDashboardFile() {
      this.loadDashboard(this.selectedDashboardFile);
    },
    directUploadEndpoint() {
      this.initUpload();
    },
    unsavedChanges() {
      this.unsavedChanges_ = this.unsavedChanges;
    },
    unsavedChanges_() {
      this.$emit('unsaved-changes', this.unsavedChanges_);
    },
    activeDashboard: {
      handler() {
        this.unsavedChanges_ = true && this.inEditMode;
      },
      deep: true,
    },
  },
  computed: {
    isEditable() {
      return this.directUpload !== null;
    },
  },
  methods: {
    initUpload() {
      if (!this.directUploadEndpoint) {
        return;
      }

      this.directUpload = new DirectUpload(
        this.directUploadEndpoint,
        this.onLayoutUploadSuccess,
        this.onLayoutUploadError,
      );
    },
    addPanel(selectedPanel) {
      // Always add panel manually at the end. The lib would place it at the first free spot which could destroy the
      // existing layout.
      const maxY = Math.max(...this.activeDashboard.panels.map((panel) => panel.y + panel.h));

      const item = {
        x: 0,
        y: maxY,
        w: 4,
        h: 4,
        i: kadi.utils.randomAlnum(),
        title: $t('Title'),
        subtitle: $t('Subtitle'),
        settings: null,
        viewComponent: selectedPanel.viewComponent,
        settingsComponent: selectedPanel.settingsComponent,
      };

      this.activeDashboard.panels.push(item);
    },
    removePanel(selectedPanel) {
      const index = this.activeDashboard.panels.indexOf(selectedPanel);
      if (index > -1) {
        this.activeDashboard.panels.splice(index, 1);
      }
    },
    findPanel(i) {
      return this.activeDashboard.panels.find((item) => item.i === i);
    },
    enterEditMode() {
      this.inEditMode = true;
      this.editModeDashboard = kadi.utils.deepClone(this.activeDashboard);

      // Switch references so that we see the copy of the original dashboard.
      [this.activeDashboard, this.editModeDashboard] = [this.editModeDashboard, this.activeDashboard];

      this.$nextTick(() => this.unsavedChanges_ = false);
    },
    cancelEditMode() {
      // Switch back to the original (unchanged) dashboard.
      [this.activeDashboard, this.editModeDashboard] = [this.editModeDashboard, this.activeDashboard];
      this.editModeDashboard.panels = [];

      this.leaveEditMode();

      // New dashboard is not saved and canceled.
      if (!this.selectedDashboardFile && this.dashboardFiles_.length > 0) {
        this.selectedDashboardFile = this.dashboardFiles_[0];
      }
    },
    leaveEditMode() {
      this.inEditMode = false;
      this.editedPanel = null;
    },
    newDashboard() {
      this.selectedDashboardFile = null;

      this.initDashboard({
        name: kadi.utils.randomAlnum(),
        panels: [],
      });

      this.enterEditMode();
    },
    initDashboard(dashboard) {
      if (!dashboard) {
        return;
      }

      this.resetDashboard();

      this.activeDashboard = dashboard;
      this.state = 'loaded';

      this.saveCheckpoint();
    },
    resetDashboard() {
      this.resetCheckpoints();
      this.leaveEditMode();

      this.activeDashboard = {
        name: 'dashboard',
        panels: [],
      };

      this.editModeDashboard = {
        name: 'dashboard',
        panels: [],
      };

      this.state = 'empty';
    },
    saveDashboard() {
      if (!this.isEditable || !this.activeDashboard.name) {
        kadi.alerts.danger($t('Error saving dashboard.'));
        return;
      }

      const filename = `${this.activeDashboard.name}.json`;

      const file = new File([JSON.stringify(this.activeDashboard, null, 2)], filename);
      const upload = this.directUpload.create({
        file,
        size: file.size,
      });

      upload.name = filename;
      upload.forceReplace = false;
      upload.storageType = 'local';

      this.directUpload.upload(upload);
    },
    loadDashboard(dashboardFile) {
      if (!dashboardFile) {
        return;
      }

      this.state = 'loading';

      axios.get(dashboardFile._links.download)
        .then((response) => {
          this.initDashboard(response.data);
        })
        .catch((error) => {
          kadi.alerts.danger($t('Error loading dashboard.'), {request: error.request});
        });
    },
    deleteDashboard() {
      if (!this.selectedDashboardFile) {
        return;
      }

      if (!window.confirm($t('Are you sure you want to delete this file?'))) {
        return;
      }

      axios.delete(this.selectedDashboardFile._actions.delete)
        .then(() => {
          kadi.alerts.success($t('File deleted successfully.'), {scrollTo: false});

          this.dashboardFiles_ = this.dashboardFiles_.filter((file) => file.id !== this.selectedDashboardFile.id);

          if (this.dashboardFiles_.length === 0) {
            this.selectedDashboardFile = null;
            this.resetDashboard();
          } else {
            this.selectedDashboardFile = this.dashboardFiles_[0];
          }
        })
        .catch((error) => {
          kadi.alerts.danger($t('Error deleting file.'), {request: error.request});
        });
    },
    showPanelSettings(panel) {
      this.editedPanel = panel;
      this.$refs.panelSettings.show();
    },
    updatePanelSettings(editedPanel) {
      const panel = this.findPanel(editedPanel.i);

      panel.title = editedPanel.title;
      panel.subtitle = editedPanel.subtitle;
      panel.settings = editedPanel.settings;
    },
    getCheckpointData() {
      return kadi.utils.deepClone(this.activeDashboard);
    },
    restoreCheckpointData(data) {
      this.activeDashboard = kadi.utils.deepClone(data);
    },
    onLayoutUploadSuccess(upload, data) {
      if (!upload.replacedFile) {
        this.dashboardFiles_.push(data);
        this.selectedDashboardFile = data;
      }

      this.unsavedChanges_ = false;
      this.saveCheckpoint();
      this.leaveEditMode();

      kadi.alerts.success($t('Dashboard saved successfully.'), {type: 'success', scrollTo: false});
    },
    onLayoutUploadError(error, upload) {
      if (error.request.status === 409) {
        const replaceMsg = `${$t(
          'A file with the name \'{{filename}}\' already exists in the current record.',
          {filename: upload.name},
        )}\n${$t('Do you want to replace it?')}`;

        return window.confirm(replaceMsg);
      }

      kadi.alerts.danger($t('Error saving dashboard.'), {request: error.request});

      return false;
    },
    beforeUnload(e) {
      if (this.unsavedChanges_) {
        e.preventDefault();
        (e || window.event).returnValue = '';
        return '';
      }
      return null;
    },
  },
  mounted() {
    const sortByName = (a, b) => (a.name.toLowerCase() > b.name.toLowerCase() ? 1 : -1);

    if (kadi.globals.environment === 'development') {
      this.availablePanels.push({
        'name': 'Empty Panel',
        'viewComponent': null,
        'settingsComponent': null,
      });
    }

    // Sort the list of available panels in ascending order for better UX.
    this.availablePanels.sort(sortByName);

    this.initUpload();

    this.dashboardFiles_ = kadi.utils.deepClone(this.dashboardFiles).sort(sortByName);
    this.selectedDashboardFile = this.dashboardFiles_.length > 0 ? this.dashboardFiles_[0] : null;

    window.addEventListener('beforeunload', this.beforeUnload);
  },
  beforeDestroy() {
    this.editor.destroy();
    window.removeEventListener('beforeunload', this.beforeUnload);
  },
};
</script>
