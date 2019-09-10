Vue.component('dynamic-selection', {
  props: {
    endpoint: String,
    multiple: Boolean,
    isField: {
      type: Boolean,
      default: false
    },
    id: {
      type: String,
      default: ''
    },
    label: {
      type: String,
      default: ''
    },
    name: {
      type: String,
      default: ''
    },
    errors: {
      type: Array,
      default: () => []
    },
    description: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: 'Search'
    },
    noResults: {
      type: String,
      default: 'No results found'
    },
    params: {
      type: Object,
      default: () => {}
    },
    initial: {
      type: Array,
      default: () => [],
    }
  },
  mounted: function() {
    const select = $(this.$refs.select).select2({
      theme: 'bootstrap4',
      placeholder: this.placeholder,
      templateResult: data => {
        if (!data.id || !data.body) {
          return data.text;
        }
        return $(data.body);
      },
      language: {
        noResults: params => this.noResults
      },
      ajax: {
        url: this.endpoint,
        delay: 100,
        data: params => {
          return $.extend({
            page: params.page || 1,
            term: params.term
          }, this.params);
        }
      }
    });

    this.initial.forEach(option => {
      select.append(new Option(option.text, option.value, true, true)).trigger('change');
    });

    select.on('select2:select', event => this.$emit('select', event.params.data));
  },
  template: `
    <div class="form-group">
      <label class="form-control-label" :for="id" v-if="isField">{$ label $}</label>

      <div v-if="isField">
        <select class="form-control"
                :class="{'has-error': errors.length > 0}"
                :id="id"
                :name="name"
                multiple
                ref="select"
                v-if="multiple">
        </select>
        <select class="form-control"
                :class="{'has-error': errors.length > 0}"
                :id="id"
                :name="name"
                ref="select"
                v-if="!multiple">
        </select>
      </div>

      <div v-if="!isField">
        <select class="form-control" multiple ref="select" v-if="multiple">
        </select>
        <select class="form-control" ref="select" v-if="!multiple">
        </select>
      </div>

      <div v-for="error in errors" class="invalid-feedback">{$ error $}</div>
      <small class="form-text text-muted" v-if="errors.length === 0">{$ description $}</small>
    </div>
  `
});
