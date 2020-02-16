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
  <div v-if="visible">
    <div class="alert fade show" :class="'alert-' + color">
      <i class="fa" :class="'fa-' + icon" v-if="icon"></i>
      {{ message }}
    </div>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      color: null,
      icon: null,
      visible: true
    }
  },
  props: {
    message: String,
    type: {
      type: String,
      default: 'info'
    },
    timeout: {
      type: Number,
      default: 5000
    }
  },
  mounted: function() {
    if (this.timeout !== null) {
      setTimeout(() => this.visible = false, this.timeout);
    }

    this.color = this.type;

    const types = ['primary', 'secondary', 'success', 'danger', 'warning', 'info', 'light'];
    if (types.indexOf(this.type) === -1) {
      this.color = 'info';
    }

    if (this.color === 'info') {
      this.icon = 'exclamation-circle';
    } else if (this.color === 'danger') {
      this.icon = 'times-circle';
    } else if (this.color === 'warning') {
      this.icon = 'exclamation-triangle';
    } else if (this.color === 'success') {
      this.icon = 'check-circle';
    }
  }
};
</script>
