Vue.component('collapse-item', {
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
  },
  template: `
    <a data-toggle="collapse" :href="id" @click="collapseItem">
      <i class="fa" :class="iconClass"></i>
      <slot></slot>
    </a>
  `
});
