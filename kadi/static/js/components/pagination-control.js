Vue.component('pagination-control', {
  data: function() {
    return {
      page: 1,
      inputPage: 1,
      prevPage: 1
    }
  },
  props: {
    total: Number,
    perPage: Number
  },
  methods: {
    updatePage: function(page) {
      this.page = this.inputPage = page;
      if (this.page !== this.prevPage) {
        this.prevPage = this.page;
        this.$emit('update-page', this.page);
      }
    }
  },
  computed: {
    totalPages: function() {
      let totalPages = Math.ceil(this.total / this.perPage);

      if (totalPages <= 1) {
        totalPages = 1;
        this.updatePage(totalPages);
      } else if (this.page > totalPages) {
        this.updatePage(totalPages);
      }
      return totalPages;
    }
  },
  watch: {
    inputPage: function() {
      let page = this.inputPage;

      if (this.inputPage < 1 || isNaN(this.inputPage)) {
        page = 1;
      } else if (page > this.totalPages) {
        page = this.totalPages;
      } else {
        page = this.inputPage;
      }
      this.updatePage(Math.round(page));
    }
  },
  template: `
    <div class="input-group input-group-sm" v-if="totalPages > 1">
      <div class="input-group-prepend">
        <button type="button" class="btn btn-light" @click="inputPage = 1" :disabled="page === 1">
          <i class="fa fa-angle-double-left"></i>
        </button>
      </div>

      <div class="input-group-prepend">
        <button type="button" class="btn btn-light" @click="inputPage--" :disabled="page === 1">
          <i class="fa fa-angle-left"></i>
        </button>
      </div>

      <div class="input-group-prepend">
        <span class="input-group-text bg-light text-primary">Page</span>
      </div>
      <input type="text"
             v-model.number="inputPage"
             style="text-align: center; width: 50px; border: 1px solid #dfdfdf; background-color: #ffffff;">
      <div class="input-group-append">
        <span class="input-group-text bg-light text-primary">of {$ totalPages $}</span>
      </div>

      <div class="input-group-append">
        <button type="button" class="btn btn-light" @click="inputPage++" :disabled="page === totalPages">
          <i class="fa fa-angle-right"></i>
        </button>
      </div>

      <div class="input-group-append">
        <button type="button" class="btn btn-light" @click="inputPage = totalPages" :disabled="page === totalPages">
          <i class="fa fa-angle-double-right"></i>
        </button>
      </div>

      <slot name="additional"></slot>
    </div>
  `
});
