<template>
  <div class="form-group">
    <label class="form-control-label" :for="id">{{ label }}</label>

    <select class="form-control"
            :class="{'has-error': errors.length > 0}"
            :id="id"
            :name="name"
            ref="select"
            multiple>
    </select>

    <div v-for="error in errors" class="invalid-feedback">{{ error }}</div>
    <small class="form-text text-muted" v-if="errors.length === 0">{{ description }}</small>
  </div>
</template>

<script>
import 'select2';

export default {
  props: {
    id: String,
    label: String,
    name: String,
    errors: Array,
    endpoint: String,
    maxLength: {
      type: Number,
      default: 50
    },
    description: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: 'Enter or search tags'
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
      tags: true,
      maximumInputLength: this.maxLength,
      ajax: {
        url: this.endpoint,
        delay: 100,
        data: params => {
          return {
            page: params.page || 1,
            term: params.term
          };
        }
      }
    });

    this.initial.forEach(value => {
      select.append(new Option(value, value, true, true)).trigger('change');
    });
  }
};
</script>
