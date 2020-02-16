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
  }
};
</script>
