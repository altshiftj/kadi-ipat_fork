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
  <form :action="action" :method="method" :enctype="enctype" :class="classes" ref="form">
    <slot></slot>
  </form>
</template>

<script>
export default {
  props: {
    selector: {
      type: String,
      default: '#submit'
    },
    action: {
      type: String,
      default: ''
    },
    method: {
      type: String,
      default: 'post'
    },
    enctype: {
      type: String,
      default: 'application/x-www-form-urlencoded'
    },
    classes: {
      type: String,
      default: ''
    }
  },
  mounted: function() {
    const form = $(this.$refs.form);
    form.submit(() => form.find(this.selector).prop('disabled', true));
  }
};
</script>
