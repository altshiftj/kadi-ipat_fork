Vue.component('multi-field', {
  props: {
    items: Array,
    label: {
      type: String,
      default: 'Add field'
    },
    sortable: {
      type: Boolean,
      default: false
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
  template: `
    <div>
      <div ref="items">
        <div class="form-group" v-for="item in items">

          <div class="row">

            <div class="col-lg-11">
              <slot name="main" v-bind:item="item"></slot>
            </div>

            <div class="col-lg-1 text-right">
              <div class="row h-100 align-items-center">
                <div class="col-lg-6">
                  <i class="fa fa-sort sort-handle text-primary" v-if="sortable"></i>
                </div>
                <div class="col-lg-6" :class="{'offset-lg-3': !sortable}">
                  <button type="button" class="btn btn-link text-muted p-0" @click="removeField(item)">
                    <i class="fa fa-times"></i>
                  </button>
                </div>
              </div>
            </div>

          </div>

        </div>
      </div>

      <div class="row">
        <div class="col-lg-3">
          <button type="button" class="btn btn-link text-muted p-0 mb-4" @click="addField">
            <i class="fa fa-plus-square"></i>
            {$ label $}
          </button>
        </div>
        <div class="col-lg-9">
          <slot name="additional"></slot>
        </div>
      </div>
    </div>
  `
});
