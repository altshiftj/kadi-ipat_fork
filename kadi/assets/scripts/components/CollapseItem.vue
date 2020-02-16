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
  <a data-toggle="collapse" :href="id" @click="collapseItem">
    <i class="fa" :class="iconClass"></i>
    <slot></slot>
  </a>
</template>

<script>
export default {
  data: function() {
    return {
      collapsed_: false,
      cooldownHandle: null
    }
  },
  props: {
    id: String,
    collapsed: {
      type: Boolean,
      default: false
    },
    showIcon: {
      type: String,
      default: 'chevron-down'
    },
    hideIcon: {
      type: String,
      default: 'chevron-up'
    }
  },
  methods: {
    collapseItem: function() {
      if (this.cooldownHandle === null) {
        this.$emit('collapse-item', this.id);
        this.collapsed_ = !this.collapsed_;
        this.cooldownHandle = setTimeout(() => {
          this.cooldownHandle = null;
        }, 400);
      }
    }
  },
  computed: {
    iconClass: function() {
      const base = 'fa-';
      if (this.collapsed_) {
        return base + this.showIcon;
      }
      return base + this.hideIcon;
    }
  },
  mounted: function() {
    this.collapsed_ = this.collapsed;
  }
};
</script>
