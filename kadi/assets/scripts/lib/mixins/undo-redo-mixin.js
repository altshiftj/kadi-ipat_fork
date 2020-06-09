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

export default {
  data: function() {
    return {
      undoStack: [],
      undoStackIndex: 0,
      undoStackDepth: 10
    }
  },
  methods: {
    getCheckpointData: function() {
      throw "'getCheckpointData' not implemented.";
    },
    restoreCheckpointData: function(data) {
      throw "'restoreCheckpointData' not implemented.";
    },
    verifyCheckpointData: function(currentData, newData) {
      return true;
    },
    saveCheckpoint: function() {
      const checkpointData = this.getCheckpointData();
      // Give the caller the possibility to not create a new checkpoint after all, e.g. if the data did not actually
      // change but a checkpoint was triggered anyway.
      if (this.undoStack.length > 0
          && !this.verifyCheckpointData(this.undoStack[this.undoStackIndex], checkpointData)) {
        return;
      }

      this.undoStack.splice(this.undoStackIndex + 1);
      this.undoStack.push(checkpointData);
      this.undoStackIndex = this.undoStack.length - 1;

      if (this.undoStack.length > this.undoStackDepth) {
        this.undoStack.shift();
        this.undoStackIndex--;
      }
    },
    resetCheckpoints: function() {
      this.undoStack = [];
      this.undoStackIndex = 0;
    },
    undo: function() {
      if (this.undoable) {
        this.undoStackIndex--;
        this.restoreCheckpointData(this.undoStack[this.undoStackIndex]);
      }
    },
    redo: function() {
      if (this.redoable) {
        this.undoStackIndex++;
        this.restoreCheckpointData(this.undoStack[this.undoStackIndex]);
      }
    }
  },
  computed: {
    undoable: function() {
      return this.undoStackIndex > 0;
    },
    redoable: function() {
      return this.undoStackIndex < (this.undoStack.length - 1);
    }
  }
};
