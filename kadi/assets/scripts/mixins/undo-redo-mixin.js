export default {
  data: function() {
    return {
      undoStack: [],
      undoStackIndex: 0,
      undoStackDepth: 10
    }
  },
  computed: {
    undoable: function() {
      return this.undoStackIndex > 0;
    },
    redoable: function() {
      return this.undoStackIndex < (this.undoStack.length - 1);
    }
  },
  methods: {
    getCheckpointData: function() {
      throw "'getCheckpointData' not implemented.";
    },
    restoreCheckpointData: function(data) {
      throw "'restoreCheckpointData' not implemented.";
    },
    saveCheckpoint: function() {
      const checkpointData = this.getCheckpointData();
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
      this.saveCheckpoint();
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
  }
}
