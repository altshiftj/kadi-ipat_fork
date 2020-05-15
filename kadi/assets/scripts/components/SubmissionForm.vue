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
  <form :action="action" :method="method" :enctype="enctype" @change="unsavedChanges = true" ref="form">
    <slot></slot>
  </form>
</template>

<script>
export default {
  data: function() {
    return {
      isSubmitted: false,
      unsavedChanges: false,
      beforeunloadHandler: null
    }
  },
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
    checkDirty: {
      type: Boolean,
      default: true
    }
  },
  methods: {
    clean: function() {
      this.unsavedChanges = false;
    }
  },
  mounted: function() {
    const form = $(this.$refs.form);
    form.submit(() => {
      this.isSubmitted = true;
      form.find(this.selector).prop('disabled', true);
    });

    if (this.checkDirty) {
      this.beforeunloadHandler = window.addEventListener('beforeunload', e => {
        // Note that this does not work with multiple forms on the same page, as each of them has their own handler and
        // we can't know wether any other form is submitted or not.
        if (!this.isSubmitted && this.unsavedChanges) {
          e.preventDefault();
          (e || window.event).returnValue = '';
          return '';
        }
      });
    }
  },
  beforeDestroy() {
    if (this.beforeunloadHandler) {
      window.removeEventListener('beforeunload', this.beforeunloadHandler);
    }
  }
};
</script>
