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
  <span>{{ fromNow }}</span>
</template>

<script>
import moment from 'moment';

export default {
  data: function() {
    return {
      fromNow: null
    }
  },
  props: {
    timestamp: String,
    interval: {
      type: Number,
      default: 60000
    },
    locale: {
      type: String,
      default: kadi.js_resources.locale
    }
  },
  methods: {
    updateTimestamp: function() {
      this.fromNow = moment.utc(this.timestamp).locale(this.locale).fromNow();
    }
  },
  watch: {
    timestamp: function() {
      this.updateTimestamp();
    }
  },
  mounted: function() {
    this.updateTimestamp();
    setInterval(() => this.updateTimestamp(), this.interval);
  }
};
</script>
