export default {
  data: function() {
    return {
      stack: [],
      currentStackIndex: 0,
      maxStackDepth: 10
    }
  },
  computed: {
    undoable: function() {
      return this.currentStackIndex > 0;
    },
    redoable: function() {
      return this.currentStackIndex < (this.stack.length - 1);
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
      this.stack.splice(this.currentStackIndex + 1);
      this.stack.push(checkpointData);
      this.currentStackIndex = this.stack.length - 1;

      if (this.stack.length > this.maxStackDepth) {
        this.stack.shift();
        this.currentStackIndex--;
      }
    },
    resetCheckpoints: function() {
      this.stack = [];
      this.currentStackIndex = 0;
      this.saveCheckpoint();
    },
    undo: function() {
      if (this.undoable) {
        this.currentStackIndex--;
        this.restoreCheckpointData(this.stack[this.currentStackIndex]);
      }
    },
    redo: function() {
      if (this.redoable) {
        this.currentStackIndex++;
        this.restoreCheckpointData(this.stack[this.currentStackIndex]);
      }
    }
  }
}
