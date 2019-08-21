Vue.component('object-views', {
  data: function() {
    return {
      objects: [],
      filteredObjects: [],
      page: 1,
      initialized: false
    }
  },
  props: {
    title: String,
    placeholder: String,
    endpoint: String,
    perPage: {
      type: Number,
      default: 10
    }
  },
  computed: {
    paginatedObjects: function() {
      return kadi.paginateList(this.filteredObjects, this.page, this.perPage);
    }
  },
  mounted: function() {
    $.ajax(this.endpoint)
    .done(data => {
      this.objects = data;
      this.initialized = true;
    }).fail(xhr => kadi.alerts.alert('Error loading resources.', {xhr: xhr, type: 'danger'}));
  },
  template: `
    <div>
      <p>
        <strong>{$ title $}</strong>
        <span class="badge badge-pill badge-light text-muted">{$ objects.length $}</span>
      </p>

      <div class="card-columns">
        <div v-for="object in paginatedObjects">
          <a :href="object._links.view">
            <div class="card mb-3">
              <div class="card-body py-2">

                <img class="img-thumbnail float-right mb-2"
                     width="75"
                     v-if="object._links.image"
                     :src="object._links.image">

                <small>
                  <i class="fa pr-1" :class="{'fa-lock': object.visibility === 'private',
                                              'fa-lock-open': object.visibility === 'public'}">
                  </i>
                </small>

                <strong>{$ object.title $}</strong>
                <br>
                <small>@{$ object.identifier $}</small>
                <br>
                <small class="text-muted" v-if="object.plain_description">
                  {$ kadi.truncate(object.plain_description, 200) $}
                </small>
                <small class="text-muted" v-if="!object.plain_description">
                  <em>No description.</em>
                </small>

              </div>
            </div>
          </a>
        </div>
      </div>

      <em class="text-muted" v-if="filteredObjects.length === 0 && initialized">{$ placeholder $}</em>

      <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

      <list-control :list="objects"
                    :total="filteredObjects.length"
                    :filter-props="['title', 'identifier', 'plain_description']"
                    :per-page="perPage"
                    @update-page="page = $event"
                    @filter-items="filteredObjects = $event">
      </list-control>

    </div>
  `
});
