Vue.component('markdown-popover', {
  data: function() {
    return {
      items: [
        ['Heading', '<code># Heading<br>## Heading<br>### Heading</code>'],
        ['Horizontal Rule', '<code>---</code>'],
        ['Bold', '<code>**bold**</code>'],
        ['Italic', '<code>*italic*</code>'],
        ['Strikethrough', '<code>~~strikethrough~~</code>'],
        ['Ordered List', '<code>1. First<br>2. Second</code>'],
        ['Unordered List', '<code>- First<br>- Second</code>'],
        ['Link', '<code>[link](http://example.com "Optional Title")</code>'],
        ['Image', '<code>![alt text](http://example.com/image.jpeg "Optional Title")</code>'],
        ['Table', '<code>| Header1 | Header2 |<br>| ------- | ------- |<br>| Content | Content |</code>'],
        ['Inline Code', '<code>`code`</code>'],
        ['Multiline Code', '<code>```<br>code<br>```</code>'],
        ['Footnote', '<code>Footnote[^first]<br>[^first]: Text</code>'],
        ['Subscript/Superscript', '<code>1^st^<br>H~2~O</code>']
      ]
    }
  },
  template: `
    <popover-toggle title="Markdown cheat sheet"
                    toggle-class="btn btn-sm btn-light text-muted"
                    width="500px"
                    placement="left"
                    trigger="click">

      <template v-slot:toggle>
        <i class="fa fa-info-circle"></i>
        Markdown cheat sheet
      </template>

      <template v-slot:content>
        <table class="table table-striped">
          <tbody>
            <tr v-for="item in items">
              <td>{$ item[0] $}</td>
              <td v-html="item[1]"></td>
            </tr>
          </tbody>
        </table>
        <p>
          <small>Note: For security reasons HTML tags are disabled.</small>
        </p>
      </template>

    </popover-toggle>
  `
});



