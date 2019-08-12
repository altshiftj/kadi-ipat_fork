Vue.component('pagination-control', {
  data: function() {
    return {
      page: 1
    }
  },
  props: {
    list: Array,
    perPage: Number
  },
  methods: {
    updatePage: function(page) {
      if (page < 1 || isNaN(page)) {
        this.page = 1;
      } else if (page > this.totalPages) {
        this.page = this.totalPages;
      } else {
        this.page = page;
      }
      this.page = Math.round(this.page);
      this.$emit('update-page', this.page);
    }
  },
  computed: {
    totalPages: function() {
      let totalPages = Math.ceil(this.list.length / this.perPage);
      if (totalPages <= 1) {
        totalPages = 1;
        this.page = 1;
      } else if (this.page > totalPages) {
        this.page = totalPages;
      }
      this.$emit('update-page', this.page);
      return totalPages;
    }
  },
  watch: {
    page: function() {
      this.updatePage(this.page);
    }
  },
  template: `
    <div class="input-group input-group-sm" v-if="totalPages > 1">
      <div class="input-group-prepend">
        <button type="button" class="btn btn-light" @click="updatePage(1)" :disabled="page === 1">
          <i class="fa fa-angle-double-left"></i>
        </button>
      </div>

      <div class="input-group-prepend">
        <button type="button" class="btn btn-light" @click="updatePage(page - 1)" :disabled="page === 1">
          <i class="fa fa-angle-left"></i>
        </button>
      </div>

      <div class="input-group-prepend">
        <span class="input-group-text bg-light text-primary">Page</span>
      </div>
      <input type="text"
             v-model.number="page"
             style="text-align: center; width: 50px; border: 1px solid #dfdfdf; background-color: #ffffff;">
      <div class="input-group-append">
        <span class="input-group-text bg-light text-primary">of {$ totalPages $}</span>
      </div>

      <div class="input-group-append">
        <button type="button" class="btn btn-light" @click="updatePage(page + 1)" :disabled="page === totalPages">
          <i class="fa fa-angle-right"></i>
        </button>
      </div>

      <div class="input-group-append">
        <button type="button" class="btn btn-light" @click="updatePage(totalPages)" :disabled="page === totalPages">
          <i class="fa fa-angle-double-right"></i>
        </button>
      </div>
    </div>
  `
});
