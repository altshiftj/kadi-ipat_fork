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
  <!-- Prevent newlines from getting rendered as space. -->
  <span><!--
 --><popover-toggle trigger="hover" toggle-class="" placement="bottom"><!--
   --><template v-slot:toggle><!--
     --><a :href="url"><!--
       --><strong>{{ displayname }}</strong><!--
     --></a><!--
   --></template><!--

   --><template v-slot:content><!--
     --><span class="row"><!--
       --><span :class="{'col-4': image}"><!--
         --><img class="img-thumbnail rounded" :src="image + '?ts=' + timestamp" v-if="image" width="75"><!--
       --></span><!--

       --><span :class="{'col-8': image, 'col-12': !image}"><!--
         --><strong>{{ displayname }}</strong><!--
         --><br><!--
         --><p>@{{ username }}</p><!--
         --><span class="text-muted">{{ type }} account</span><!--
       --></span><!--
     --></span><!--
   --></template><!--
 --></popover-toggle><!--
--></span>
</template>

<script>
export default {
  props: {
    displayname: String,
    username: String,
    type: String,
    url: String,
    timestamp: String,
    image: {
      type: String,
      default: null
    }
  }
};
</script>
