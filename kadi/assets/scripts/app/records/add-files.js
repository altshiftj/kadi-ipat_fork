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

import CanvasPainter from 'scripts/lib/components/CanvasPainter.vue';
import UploadManager from 'scripts/lib/components/UploadManager.vue';

new Vue({
  el: '#vm',
  components: {
    CanvasPainter,
    UploadManager,
  },
  data: {
    filename: '',
    renderDrawingTab: false,
    unsavedChanges: false,
  },
  methods: {
    dataURLtoFile(dataurl, filename) {
      const bstr = atob(dataurl.split(',')[1]);
      let n = bstr.length;
      const u8arr = new Uint8Array(n);

      while (n) {
        u8arr[n - 1] = bstr.charCodeAt(n - 1);
        n -= 1;
      }
      return new File([u8arr], filename);
    },
    saveCanvas(canvas) {
      let filename = this.filename;
      if (!filename.endsWith('.png')) {
        filename += '.png';
      }

      const file = this.dataURLtoFile(canvas.toDataURL(), filename);
      this.$refs.navTabs.changeTab('upload-files');
      this.$refs.uploadManager.addFile(file);

      this.unsavedChanges = false;
    },
    changeTab(id) {
      // If we render the drawing component before it is shown, its size cannot be initialized correctly.
      if (id === 'upload-drawing') {
        this.renderDrawingTab = true;
      }
    },
  },
});
