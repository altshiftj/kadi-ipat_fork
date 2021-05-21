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
  <div class="socket" :class="[type, socket.name, used ? 'used' : '']">
    <div v-if="multi">+</div>
  </div>
</template>

<style lang="scss" scoped>
@import 'styles/workflows/workflow-editor.scss';

.socket {
  align-items: center;
  background: white;
  border: 2px solid $socket-color;
  border-radius: $socket-size / 2.0;
  box-sizing: border-box;
  cursor: pointer;
  display: inline-flex;
  height: $socket-size;
  justify-content: center;
  margin: $socket-margin;
  position: relative;
  vertical-align: middle;
  width: $socket-size;
  z-index: 2;

  &.input {
    margin-left: -$socket-size / 2;
  }

  &.output {
    margin-right: -$socket-size / 2;
  }

  &.used {
    background: $socket-color;
    border: 2px solid #c9c9c9;
  }

  &:hover {
    border-width: 4px;
  }

  /* Socket types. */

  &.bool {
    background: #fa5a5a;
    color: darken(#fa5a5a, 25%);
  }

  &.dep {
    background: #72de6d;
    color: darken(#72de6d, 25%);
  }

  &.env {
    background: #636363;
    color: darken(#636363, 25%);
  }

  &.float {
    background: #77dfed;
    color: darken(#77dfed, 25%);
  }

  &.int {
    background: #c660fc;
    color: darken(#c660fc, 25%);
  }

  &.stdio {
    background: #ebe836;
    color: darken(#ebe836, 25%);
  }

  &.str {
    background: #6b9fff;
    color: darken(#6b9fff, 25%);
  }
}
</style>

<script>
import VueRenderPlugin from 'rete-vue-render-plugin';

export default {
  extends: VueRenderPlugin.Socket,
  props: {
    used: Boolean,
    multi: Boolean,
  },
};
</script>
