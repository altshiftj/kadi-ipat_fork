Vue.component('identity-popover', {
  props: {
    title: String,
    identifier: String,
    type: String,
    url: String,
    image: {
      type: String,
      default: null
    }
  },
  template: `
    <span>
      <popover-toggle trigger="hover" toggle-class="" placement="bottom">

        <template v-slot:toggle>
          <a :href="url">
            <strong>{$ title $}</strong>
          </a>
        </template>

        <template v-slot:content>
          <span class="row">
            <span :class="{'col-lg-4': image}">
              <img class="img-thumbnail rounded" :src="image" v-if="image" width="75">
            </span>
            <span :class="{'col-lg-8': image, 'col-lg-12': !image}">
              <strong>{$ title $}</strong>
              <br>
              <p>@{$ identifier $}</p>
              <span class="text-muted">Account type: {$ type $}</span>
            </span>
          </span>
        </template>

      </popover-toggle>
    </span>
  `
});

