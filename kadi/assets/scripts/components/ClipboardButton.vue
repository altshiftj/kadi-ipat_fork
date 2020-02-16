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
  <button class="btn" :class="classes" ref="trigger" @click="copy">
    <slot>
      <i class="fas fa-copy"></i>
    </slot>
  </button>
</template>

<script>
export default {
  props: {
    content: String,
    tooltip: {
      type: Boolean,
      default: true
    },
    classes: {
      type: String,
      default: ''
    }
  },
  methods: {
    copy: function() {
      const textArea = document.createElement('textarea');
      textArea.value = this.content;
      document.body.appendChild(textArea);
      textArea.focus();
      textArea.select();
      document.execCommand('copy');
      document.body.removeChild(textArea);
    }
  },
  mounted: function() {
    if (this.tooltip) {
      $(this.$refs.trigger).tooltip({title: 'Copy to clipboard'});
    }
  }
};
</script>
