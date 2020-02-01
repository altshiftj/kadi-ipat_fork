<template>
  <div class="form-group required">
    <label class="form-control-label" :for="id">{{ label }}</label>
    <input :id="id"
           :name="name"
           type="password"
           required="required"
           v-model="password"
           class="form-control"
           :class="{'has-error': errors.length > 0}">

    <div class="progress border mt-1" style="height: 5px;">
      <div class="progress-bar text-dark"
           :class="'bg-' + strength.color"
           :style="{ width: strength.progress + '%' }">
      </div>
    </div>

    <small class="float-right" :class="'text-' + strength.color">{{ strength.text }}</small>
    <div v-for="error in errors" class="invalid-feedback">{{ error }}</div>
    <small class="form-text text-muted" v-if="errors.length === 0">{{ description }}</small>
  </div>
</template>

<script>
import zxcvbn from 'zxcvbn';

export default {
  data: function() {
    return {
      password: ''
    }
  },
  props: {
    label: String,
    id: String,
    name: String,
    errors: Array,
    initialValue: String,
    description: {
      type: String,
      default: ''
    }
  },
  computed: {
    strength: function() {
      if (this.password.length === 0) {
        return {color: 'danger', progress: 0, text: ''};
      }

      const score = zxcvbn(this.password).score;
      switch(score) {
        case 0: return {color: 'danger', progress: 20, text: 'Very weak'};
        case 1: return {color: 'danger', progress: 40, text: 'Weak'};
        case 2: return {color: 'warning', progress: 60, text: 'Medium'};
        case 3: return {color: 'success', progress: 80, text: 'Good'};
        case 4: return {color: 'success', progress: 100, text: 'Very good'};
      }
    }
  },
  mounted: function() {
    this.password = this.initialValue;
  }
};
</script>
