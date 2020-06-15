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
  <div class="node" :class="[selected(), node.name] | kebab">
    <div class="title" :title="node.nodeDescription || ''">{{ node.name }}</div>
    <div class="content">
      <!-- Inputs-->
       <div class="column" v-if="node.controls.size > 0 || node.inputs.size > 0">
        <div class="inputs" v-for="input in inputs()" :key="input.title" style="text-align: left">
          <Socket v-socket:input="input"
                  type="input"
                  :socket="input.socket"
                  :used="input.connections.length > 0">
          </Socket>
          <div class="input-title" v-if="input.param.required" :title="input.param.description || 'none'">{{ input.name + "*" }}</div><!--v-show="!input.showControl()"-->
          <div class="input-title" v-else :title="input.param.description">{{ input.name }}</div> <!-- v-show="!input.showControl()"-->
          <div class="input-control" v-show="input.showControl()" v-control="input.control" ></div><!-- style="margin-left:-60px"-->
          <div class="fa fa-exclamation-triangle" v-if="input.param.relations && paramDependenceError" :title="input.message"></div>
        </div>
        <!-- Controls-->
        <div class="control" v-for="control in controls()" v-control="control"></div>
      </div>
      <!-- Outputs-->
      <div class="column">
        <div class="outputs" v-for="output in outputs()" :key="output.key" style="text-align: right">
          <div class="output-title" style="margin-left:20px">{{ output.name }}</div>
          <Socket v-socket:output="output"
                  type="output"
                  :socket="output.socket"
                  :used="output.connections.length > 0">
          </Socket>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import VueRenderPlugin from 'rete-vue-render-plugin';
import Socket from './Socket.vue';


export default {
  data() {
    return {
      paramDependenceError: false // <---- TODO: (for error messages) change this when dis/connected or manually put a value in any related parameters
    }
  },
  mixins: [VueRenderPlugin.mixin],
  components: {
    Socket: Socket
  },
  updated: function() {
    this.$nextTick(function() {
      this.editor.view.updateConnections({node: this.node});
    });
    // TODO (for error messages)
    // editor.on('connectioncreated connectionremoved', () => {
    //   if(1) {
    //     this.paramDependenceError = !(this.paramDependenceError);
    //     //console.log(this.node.getConnections({node: this.node}))
    //   }
    // })
  }
}
</script>

<style lang="scss" scoped>
@import 'styles/workflows/workflow-editor.scss';

.node {
  color: white;
  background: #2c3e50;
  border: 2px solid white;
  border-radius: 10px;
  cursor: pointer;
  min-width: 180px;
  height: auto;
  padding-bottom: 6px;
  box-sizing: border-box; //content-box;
  position: relative;
  -webkit-user-select: none;
     -moz-user-select: none;
      -ms-user-select: none;
          user-select: none;

  &:hover {
    background: #3a5169;
  }

  &.selected {
    background: #4f6e8f;
  }

  .title {
    font-size: 18px;
    font-weight: bold;
    padding: 8px;
  }

  .output { // sockets!
    text-align: right;
  }

  .input { // sockets!
    text-align: left;
  }

  .input-title,.output-title {
    vertical-align: middle;
    display: inline-block;
    font-size: 14px;
    margin: $socket-margin;
    margin-left: 0px;
    line-height: $socket-size;
  }

  .input-control {
    z-index: 1;
    width: calc(100% - #{$socket-size + 2 * $socket-margin});
    //min-height: 0px;
    vertical-align: middle;
    display: inline-block;
  }

  .control {
    padding: $socket-margin $socket-size / 2 + $socket-margin;
  }

  .content {
    display: table;
    width: 100%;

    .column {
      display: table-cell;
      white-space: nowrap;

      &:not(:last-child) {
        padding-right: 20px;
      }
    }
  }
}

</style>
