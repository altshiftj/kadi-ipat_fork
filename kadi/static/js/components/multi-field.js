Vue.component('multi-field', {
  props: {
    items: Array,
    resetState: Boolean,
    addName: {
      type: String,
      default: 'Add field'
    },
    sortable: {
      type: Boolean,
      default: false
    },
    minFields: {
      type: Number,
      default: 1
    }
  },
  methods: {
    addField: function() {
      this.$emit('add-field');
    },
    removeField: function(item) {
      this.$emit('remove-field', item);
    }
  },
  mounted: function() {
    if (this.sortable) {
      new Sortable(this.$refs.items, {
        animation: 150,
        handle: '.sort-handle'
      });
    }
  },
  watch: {
    resetState: function() {
      const toAdd = Math.max(this.minFields - this.items.length, 0);
      for (let i = 0; i < toAdd; i++) {
        this.addField();
      }
    }
  },
  template: `
    <div>
      <div ref="items">
        <div class="form-group" v-for="item in items">
          <div class="row">
            <div class="col-lg-11">
              <slot name="main" v-bind:item="item"></slot>
            </div>

            <div class="col-lg-1 text-right">
              <i class="fa fa-sort sort-handle text-primary mr-2" v-if="sortable"></i>
              <button type="button" class="btn btn-link text-muted" @click="removeField(item)">
                <i class="fa fa-times"></i>
              </button>
            </div>
          </div>

          <slot name="additional" v-bind:item="item"></slot>
        </div>
      </div>

      <div class="row">
        <div class="col-lg-3">
          <button type="button" class="btn btn-link text-muted p-0 mb-4" @click="addField">
            <i class="fa fa-plus-square"></i>
            {$ addName $}
          </button>
        </div>
        <div class="col-lg-9">
          <slot name="side"></slot>
        </div>
      </div>
    </div>
  `
});
